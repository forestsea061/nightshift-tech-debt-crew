import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ledger import by_category, largest, top_categories, total  # noqa: E402


ENTRIES = [
    {"amount": 10, "category": "food"},
    {"amount": 30, "category": "rent"},
    {"amount": 5, "category": "food"},
]


class TestLedger(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(ENTRIES), 45)

    def test_empty_list(self):
        self.assertEqual(total([]), 0.0)

    def test_by_category(self):
        self.assertEqual(by_category(ENTRIES), {"food": 15, "rent": 30})

    def test_largest(self):
        self.assertEqual(largest(ENTRIES)["category"], "rent")

    def test_top_categories(self):
        self.assertEqual(
            top_categories(ENTRIES, 1),
            [("rent", 30.0)]
        )
        self.assertEqual(
            top_categories(ENTRIES, 2),
            [("rent", 30.0), ("food", 15.0)]
        )
        self.assertEqual(
            top_categories(ENTRIES, 5),
            [("rent", 30.0), ("food", 15.0)]
        )
        self.assertEqual(
            top_categories([], 2),
            []
        )
        # Test tie handling
        tie_entries = [
            {"amount": 10, "category": "a"},
            {"amount": 10, "category": "b"},
        ]
        res = top_categories(tie_entries, 1)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0][1], 10.0)



if __name__ == "__main__":
    unittest.main()
