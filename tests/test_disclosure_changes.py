import unittest

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from scripts.disclosure_changes import align_paragraphs, measure_changes


class ParagraphAlignmentTests(unittest.TestCase):
    def test_matches_identical_chunks_by_occurrence_even_with_zero_vectors(self):
        vectors = csr_matrix([[0.0, 0.0], [1.0, 0.0]])
        self.assertEqual(align_paragraphs([0, 0], [0, 1, 0, 0], vectors), {
            0: (0, 1.0), 2: (1, 1.0),
        })

    def test_assignment_keeps_one_to_one_matches_and_can_leave_chunks_unmatched(self):
        vectors = np.array([[1, 0], [0, 1], [0.8, 0.6], [1, 0], [-1, -1]])
        matches = align_paragraphs([0, 1], [2, 3, 4], vectors)
        self.assertEqual(matches, {0: (1, 0.6), 1: (0, 1.0)})

    def test_summaries_preserve_addition_and_removal_denominators(self):
        pairs = pd.DataFrame([{"accession": "new", "accession_prior": "old"}])
        by_accession = {
            "old": {"mdna": [0, 1, 1], "risk_factors": [1]},
            "new": {"mdna": [0, 2], "risk_factors": [2]},
        }
        features, details = measure_changes(pairs, by_accession, ["same", "prior", "current"],
                                            np.eye(3), review=True)
        self.assertAlmostEqual(features.loc["new", "mdna_removed_share"], 2 / 3)
        self.assertEqual(features.loc["new", "mdna_added_share"], 0.5)
        self.assertEqual(features.loc["new", "risk_factors_mean_change"], 0.0)
        self.assertEqual(features.loc["new", "risk_factors_removed_share"], 1.0)
        self.assertEqual(details.loc[0, "prior_text"], "same")
        self.assertTrue(details.loc[1:, "prior_text"].isna().all())


if __name__ == "__main__":
    unittest.main()
