import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ledger import by_category, largest, total  # noqa: E402

ENTRIES = [
    {"amount": 10, "category": "food"},
    {"amount": 30, "category": "rent"},
    {"amount": 5, "category": "food"},
]


class TestLedger(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(ENTRIES), 45)

    def test_by_category(self):
        self.assertEqual(by_category(ENTRIES), {"food": 15, "rent": 30})

    def test_largest(self):
        self.assertEqual(largest(ENTRIES)["category"], "rent")


if __name__ == "__main__":
    unittest.main()
