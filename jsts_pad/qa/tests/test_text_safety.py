#!/usr/bin/env python3
from __future__ import annotations

import unittest

from jsts_pad.text_safety import (
    MAX_DOCUMENT_CHARACTERS,
    edit_fits_document_limit,
    resulting_document_length,
)


class TextSafetyTests(unittest.TestCase):
    def test_resulting_length_accounts_for_replacement(self):
        self.assertEqual(resulting_document_length(10, 2, 3), 11)
        self.assertEqual(resulting_document_length(10, 20, 3), 3)

    def test_exact_document_limit_is_allowed(self):
        self.assertTrue(
            edit_fits_document_limit(
                MAX_DOCUMENT_CHARACTERS - 1,
                0,
                1,
            )
        )

    def test_growth_above_document_limit_is_rejected(self):
        self.assertFalse(
            edit_fits_document_limit(
                MAX_DOCUMENT_CHARACTERS,
                0,
                1,
            )
        )

    def test_replacement_can_remain_within_limit(self):
        self.assertTrue(
            edit_fits_document_limit(
                MAX_DOCUMENT_CHARACTERS,
                8,
                8,
            )
        )


if __name__ == "__main__":
    unittest.main()
