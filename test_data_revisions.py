import copy
import json
import unittest

from check_data_revisions import BASELINE, COUNTRIES, common_year, compare, parse_snapshot


class RevisionsTests(unittest.TestCase):
    def test_new_common_year_requires_all_countries(self):
        old = {(country, 2024): 70 for country in COUNTRIES}
        new = old | {(country, 2025): 80 for country in COUNTRIES - {"VNM"}}
        self.assertEqual(common_year(new), 2024)
        new["VNM", 2025] = 0
        self.assertEqual(common_year(new), 2025)
        self.assertEqual(len(compare(old, new)), 6)

    def test_revision_and_withdrawal(self):
        self.assertEqual(compare({("IDN", 2024): 80, ("SGP", 2024): 92},
                                 {("IDN", 2024): 81, ("SGP", 2024): None}),
                         [("IDN", 2024, "revised", 80, 81), ("SGP", 2024, "withdrawn", 92, None)])

    def test_validate_original_snapshot_and_duplicates(self):
        original = json.loads(BASELINE.read_bytes())
        self.assertEqual(common_year(parse_snapshot(original)), 2024)
        duplicate = copy.deepcopy(original)
        duplicate[1].append(duplicate[1][0])
        duplicate[0]["total"] += 1
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse_snapshot(duplicate)


if __name__ == "__main__":
    unittest.main()
