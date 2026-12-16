import unittest

from scripts.advance_batch import index, validate_transition


class BatchTests(unittest.TestCase):
    def test_duplicate_review_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            index([{"run_id": "a"}, {"run_id": "a"}])

    def test_changed_parent_rejected(self):
        with self.assertRaisesRegex(ValueError, "changed"):
            validate_transition({"a": {"run_manifest": "old"}}, {"a": {"run_manifest": "new"}}, {})

    def test_unreviewed_run_rejected(self):
        with self.assertRaisesRegex(ValueError, "decision"):
            validate_transition({}, {"a": {}}, {})
