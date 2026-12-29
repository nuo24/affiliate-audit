import unittest
from audit_catalog import audit


def row(number, suffix):
    return {
        "link": (
            f"https://affiliate.test/go?url=https%3A%2F%2Fshop.test%2Fp%3FitemID%3D{number}"
            + suffix
        )
    }


class AuditTest(unittest.TestCase):
    def test_duplicate_and_secondary(self):
        rows = [row(1, "&affcode=a"), row(1, "&affcode=a"), row(2, "&affcode=b")]
        result = audit({"A": rows}, True)
        self.assertEqual(result["unique_destination_host_and_item_ids"], 2)
        self.assertEqual(result["review_positions"], [("A", 3)])
        self.assertEqual(result["entries_with_one_nonblank_code"], 3)
        self.assertEqual(result["entries_with_other_codes"], 1)

    def test_missing_and_duplicate_parameters(self):
        rows = [
            row(1, "&affcode=a"),
            row(2, "&affcode="),
            row(3, "&affcode=a&affcode=a"),
            {},
        ]
        result = audit({"B": rows})
        self.assertEqual(result["missing_or_ambiguous_code"], 3)
        self.assertEqual(result["entries_without_identifiable_destination"], 1)
        self.assertNotIn("review_positions", result)

    def test_no_assumed_leader(self):
        for rows in [[], [row(1, "&affcode=a"), row(2, "&affcode=b")]]:
            with self.assertRaises(ValueError):
                audit({"A": rows})


if __name__ == "__main__":
    unittest.main()
