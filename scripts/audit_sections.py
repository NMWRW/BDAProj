"""Compare extracted text with sections linked from the source filing's contents."""

from collections import defaultdict
from itertools import groupby, islice
import re

from bs4 import BeautifulSoup, NavigableString

from scripts.parse_sections import normalize


ITEM_LABELS = {
    ("10-K", "mdna"): (r"7\.?\s+management[’']s discussion", r"7\s*A\.?\s+quantitative and qualitative"),
    ("10-Q", "mdna"): (r"2\.?\s+management[’']s discussion", r"3\.?\s+quantitative and qualitative"),
    ("10-K", "risk_factors"): (r"1\s*A\.?\s+risk factors", r"1\s*B\.?\s+(?:unresolved )?staff comments"),
    ("10-Q", "risk_factors"): (r"1\s*A\.?\s+risk factors", r"2\.?\s+unregistered sales"),
}
BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr"}
PAGE_FURNITURE = re.compile(
    r"^(?:table of contents|\d+|parts? [ivx]+(?: and [ivx]+)?\.?|"
    r".{1,90}(?:\|| / )\s*(?:form 10-[kq](?:\s*\|\s*\d+)?|\d+))$",
    re.I,
)
NUMBER = re.compile(r"^[$(€£\-−+\s]*\d[\d,.\s]*[%)]*$")
ANNUAL_REFERENCE = re.compile(r"\b(?:annual report|form 10[-–‑]k)\b", re.I)


def comparison_text(text):
    """Ignore case, punctuation, and spacing differences from inline markup."""
    return re.sub(r"[^\w]+", "", normalize(text).casefold())


def contents_targets(soup):
    """Read source link labels and resolve their fragment identifiers."""
    targets = {}
    for tag in soup.find_all(id=True):
        targets.setdefault(tag["id"], tag)
    for tag in soup.find_all("a", attrs={"name": True}):
        targets.setdefault(tag["name"], tag)

    contents = {}
    for link in soup.find_all("a", href=re.compile(r"^#")):
        fragment = link["href"][1:]
        if fragment in targets and fragment not in contents:
            label = (link.find_parent("tr") or link).get_text(" ", strip=True)
            contents[fragment] = (normalize(label), targets[fragment])
    return contents


def boundary_target(contents, pattern):
    """Check the body heading because some contents links point to other items."""
    heading = re.compile(r"^Items? " + pattern, re.I)
    body_matches = []
    for fragment, (label, target) in contents.items():
        pieces = (normalize(str(node)) for node in target.next_elements
                  if type(node) is NavigableString and node.strip())
        opening = " ".join(islice(pieces, 12))
        opening = re.sub(r"^(?:T\s*able of Contents\s+|\d+\s+|[^.!?]{1,65}\b(?:Inc|Corp)\.\s+)+",
                         "", opening, flags=re.I)
        opening = re.sub(r"\s*([’'])\s*", r"\1", opening)
        if heading.match(opening):
            body_matches.append((fragment, label, target))
    preferred = [(fragment, target) for fragment, label, target in body_matches if heading.match(label)]
    return preferred or [(fragment, target) for fragment, _, target in body_matches]


def source_content(start, end):
    """Collect visible text and table rows between two raw HTML anchors."""
    def fragments():
        for node in start.next_elements:
            if node is end:
                return
            if type(node) is NavigableString:
                yield id(node.find_parent(BLOCK_TAGS)), node.find_parent("tr"), str(node)
        raise ValueError("The end anchor does not follow the start anchor")

    prose = []
    rows = {}
    for _, group in groupby(fragments(), key=lambda fragment: fragment[0]):
        pieces = list(group)
        row = pieces[0][1]
        if row is not None:
            rows[id(row)] = row
        else:
            block = normalize("".join(text for _, _, text in pieces))
            if block and not PAGE_FURNITURE.fullmatch(block):
                prose.append(block)

    tables = defaultdict(list)
    for row in rows.values():
        cells = [normalize(cell.get_text(" ", strip=True))
                 for cell in row.find_all(["td", "th"], recursive=False)]
        tables[id(row.find_parent("table"))].append([cell for cell in cells if cell])
    return prose, list(tables.values())


def audit_sections(markup, form, extracted):
    """Yield source anchors and review findings for each requested section."""
    soup = BeautifulSoup(markup, "html.parser")
    for tag in soup.find_all(["head", "ix:header", "ix:hidden", "script", "style"]):
        if tag.parent is not None:
            tag.decompose()
    targets = contents_targets(soup)

    for section, text in extracted.items():
        short_reference = (form == "10-Q" and section == "risk_factors"
                           and bool(ANNUAL_REFERENCE.search(text or ""))
                           and len(text.split()) <= 100)
        result = {"section": section, "source_start": None, "source_end": None,
                  "short_reference": short_reference}
        matches = [boundary_target(targets, pattern) for pattern in ITEM_LABELS[form, section]]
        if any(len(hits) != 1 for hits in matches):
            result["boundary_note"] = "Could not resolve two unique contents links"
            yield result
            continue
        (result["source_start"], start), (result["source_end"], end) = (hits[0] for hits in matches)
        try:
            prose, tables = source_content(start, end)
        except ValueError as error:
            result["boundary_note"] = str(error)
            yield result
            continue

        source_rows = [" ".join(row) for table in tables for row in table]
        source_text = comparison_text(" ".join(prose + source_rows))
        extracted_text = comparison_text(text or "")
        prose_blocks = [block for block in prose if len(block.split()) >= 8]
        gaps = [block for block in prose_blocks if comparison_text(block) not in extracted_text]
        extra = [block for block in (text or "").splitlines()
                 if len(block.split()) >= 8 and not PAGE_FURNITURE.fullmatch(block)
                 and comparison_text(block) not in source_text]

        grid_rows = []
        missing_table_prose = []
        for table in tables:
            grid = sum(len(row) >= 2 for row in table) >= 2
            for row in table:
                compact_row = comparison_text(" ".join(row))
                if (grid and sum(bool(NUMBER.fullmatch(cell)) for cell in row) >= 2
                        and len(compact_row) >= 20 and compact_row in extracted_text):
                    grid_rows.append(" | ".join(row))
                missing_table_prose.extend(
                    cell for cell in row if len(cell.split()) >= 12
                    and re.search(r"[.!?](?:\s|$)", cell) and comparison_text(cell) not in extracted_text
                )

        result.update(
            boundary_note=None,
            first_source_block=prose_blocks[0] if prose_blocks else None,
            last_source_block=prose_blocks[-1] if prose_blocks else None,
            missing_prose=gaps,
            extra_blocks=extra,
            grid_rows_in_text=grid_rows,
            missing_table_prose=missing_table_prose,
            short_reference_source=" ".join(prose + source_rows) if short_reference else None,
            short_reference_matches=source_text == extracted_text if short_reference else None,
        )
        yield result
