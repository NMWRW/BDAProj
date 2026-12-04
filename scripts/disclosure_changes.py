"""Compare the narrative blocks of successive SEC filings."""

from collections import defaultdict, deque
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.metrics.pairwise import cosine_similarity


MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_MAX_TOKENS = 256
MIN_BLOCK_WORDS = 10
MATCH_COSINE = 0.50
SECTION_NAMES = ("mdna", "risk_factors")


def model_file(filename, cache_dir):
    """Read a pinned public artifact from the local Hub cache when available."""
    with warnings.catch_warnings():
        # The optional notebook progress widget is unnecessary for cached inference.
        warnings.filterwarnings("ignore", message="IProgress not found.*", module=r"tqdm\.auto")
        from huggingface_hub import hf_hub_download, try_to_load_from_cache

    cached = try_to_load_from_cache(
        MODEL_ID, filename, revision=MODEL_REVISION, cache_dir=cache_dir
    )
    if isinstance(cached, str):
        return cached
    return hf_hub_download(
        MODEL_ID, filename, revision=MODEL_REVISION, cache_dir=cache_dir, token=False
    )


class SentenceBert:
    """Run the frozen MiniLM sentence encoder with ONNX Runtime on the CPU."""

    def __init__(self, cache_dir="data/models"):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(model_file("tokenizer.json", cache_dir))
        self.tokenizer.no_truncation()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        self.session = ort.InferenceSession(
            model_file("onnx/model.onnx", cache_dir), options, providers=["CPUExecutionProvider"]
        )

    def split_section(self, text):
        """Keep narrative blocks and split long ones at a WordPiece boundary."""
        self.tokenizer.no_padding()
        paragraphs = [line.strip() for line in text.splitlines() if len(line.split()) >= MIN_BLOCK_WORDS]
        encodings = self.tokenizer.encode_batch(paragraphs, add_special_tokens=False)
        max_content_tokens = MODEL_MAX_TOKENS - self.tokenizer.num_special_tokens_to_add(False)
        chunks = []
        for paragraph, encoding in zip(paragraphs, encodings, strict=True):
            offsets = encoding.offsets
            start = 0
            while start < len(offsets):
                limit = min(start + max_content_tokens, len(offsets))
                end = limit
                if end < len(offsets):
                    # Prefer whitespace so both halves keep whole words.
                    while end > start + 1 and offsets[end - 1][1] >= offsets[end][0]:
                        end -= 1
                    if end == start + 1:
                        end = limit
                chunks.append(paragraph[offsets[start][0]:offsets[end - 1][1]])
                start = end
        return chunks

    def encode(self, chunks, batch_size=32):
        """Mean-pool unpadded token embeddings and normalize each chunk vector."""
        self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id("[PAD]"))
        # Group similar lengths to reduce padding while retaining original indices.
        order = sorted(range(len(chunks)), key=lambda index: len(chunks[index]))
        batches = []
        for start in range(0, len(order), batch_size):
            indices = order[start:start + batch_size]
            encoded = self.tokenizer.encode_batch([chunks[index] for index in indices])
            inputs = {
                "input_ids": np.asarray([item.ids for item in encoded], dtype=np.int64),
                "attention_mask": np.asarray([item.attention_mask for item in encoded], dtype=np.int64),
                "token_type_ids": np.asarray([item.type_ids for item in encoded], dtype=np.int64),
            }
            if inputs["input_ids"].shape[1] > MODEL_MAX_TOKENS:
                raise ValueError("A paragraph chunk exceeds the MiniLM token limit.")
            tokens = self.session.run(["last_hidden_state"], inputs)[0]
            mask = inputs["attention_mask"].astype(tokens.dtype)
            pooled = np.einsum("btd,bt->bd", tokens, mask) / mask.sum(axis=1, keepdims=True)
            batches.append(pooled / np.linalg.norm(pooled, axis=1, keepdims=True))
        return np.concatenate(batches)[np.argsort(order)]


def paragraph_inputs(filings, encoder):
    """Return section chunk indices by accession and a shared list of chunk texts."""
    chunk_indices = {}
    by_accession = {}
    for filing in filings.itertuples(index=False):
        by_accession[filing.accession] = {
            section: [chunk_indices.setdefault(chunk, len(chunk_indices))
                      for chunk in encoder.split_section(getattr(filing, f"{section}_blocks"))]
            for section in SECTION_NAMES
        }
    return by_accession, list(chunk_indices)


def align_paragraphs(prior_ids, current_ids, vectors, threshold=MATCH_COSINE):
    """Return accepted current-to-prior positions and their cosine similarities."""
    prior_positions = defaultdict(deque)
    for position, chunk_id in enumerate(prior_ids):
        prior_positions[chunk_id].append(position)

    matches = {}
    remaining_current = []
    for position, chunk_id in enumerate(current_ids):
        unchanged = prior_positions.get(chunk_id)
        if unchanged:
            matches[position] = (unchanged.popleft(), 1.0)
        else:
            remaining_current.append(position)

    remaining_prior = sorted(position for queue in prior_positions.values() for position in queue)
    if remaining_prior and remaining_current:
        old_vectors = vectors[[prior_ids[position] for position in remaining_prior]]
        new_vectors = vectors[[current_ids[position] for position in remaining_current]]
        scores = cosine_similarity(new_vectors, old_vectors).clip(-1, 1)
        # A dummy column for each current chunk permits it to remain unmatched.
        weights = np.hstack((scores - threshold, np.zeros((len(remaining_current), len(remaining_current)))))
        rows, columns = linear_sum_assignment(weights, maximize=True)
        for row, column in zip(rows, columns, strict=True):
            if column < len(remaining_prior) and scores[row, column] > threshold:
                matches[remaining_current[row]] = (remaining_prior[column], float(scores[row, column]))
    return matches


def measure_changes(filing_pairs, by_accession, chunks, vectors, *, review=False):
    """Summarize paragraph alignment by accession and retain review details on request."""
    features = []
    details = []
    for pair in filing_pairs.itertuples(index=False):
        summary = {"accession": pair.accession}
        for section in SECTION_NAMES:
            prior_ids = by_accession[pair.accession_prior][section]
            current_ids = by_accession[pair.accession][section]
            matches = align_paragraphs(prior_ids, current_ids, vectors)
            distances = [1 - score for _, score in matches.values()]
            summary[f"{section}_mean_change"] = float(np.mean(distances)) if distances else 0.0
            summary[f"{section}_max_change"] = max(distances, default=0.0)
            summary[f"{section}_added_share"] = 1 - len(matches) / len(current_ids)
            summary[f"{section}_removed_share"] = 1 - len(matches) / len(prior_ids)
            if review:
                for position, chunk_id in enumerate(current_ids):
                    prior_position, score = matches.get(position, (None, np.nan))
                    details.append({
                        "accession": pair.accession, "accession_prior": pair.accession_prior,
                        "section": section, "position": position + 1, "current_text": chunks[chunk_id],
                        "prior_position": None if prior_position is None else prior_position + 1,
                        "prior_text": None if prior_position is None else chunks[prior_ids[prior_position]],
                        "cosine": score,
                    })
        features.append(summary)
    return pd.DataFrame(features).set_index("accession"), pd.DataFrame(details)
