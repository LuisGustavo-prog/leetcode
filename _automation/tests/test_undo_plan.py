import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.errors import AutomationError
from core.undo_plan import (
    CreationRecord,
    content_hash,
    plan_undo,
    record_from_dict,
    record_to_dict,
)

ROOT = Path("/repo")
EXERCISES = ROOT / "exercises"
FILE = "exercises/02. Two Pointers/01. Valid Palindrome.py"


def record(file=FILE, folder_created=True, data=b"original"):
    return CreationRecord(file, folder_created, content_hash(data))


class ContentHashTests(unittest.TestCase):
    def test_same_bytes_give_same_hash(self):
        self.assertEqual(content_hash(b"abc"), content_hash(b"abc"))

    def test_different_bytes_give_different_hash(self):
        self.assertNotEqual(content_hash(b"abc"), content_hash(b"abd"))


class RecordTests(unittest.TestCase):
    def test_round_trip(self):
        original = record()
        self.assertEqual(record_from_dict(record_to_dict(original)), original)

    def test_rejects_non_dict(self):
        for bad in (None, [], "texto", 3):
            with self.assertRaises(AutomationError):
                record_from_dict(bad)

    def test_rejects_missing_or_wrong_fields(self):
        good = record_to_dict(record())
        for key in good:
            broken = dict(good)
            del broken[key]
            with self.assertRaises(AutomationError, msg=key):
                record_from_dict(broken)
        for key, value in (("file", ""), ("file", 1), ("folder_created", "sim"), ("sha256", None)):
            broken = dict(good)
            broken[key] = value
            with self.assertRaises(AutomationError, msg=key):
                record_from_dict(broken)


class PlanUndoTests(unittest.TestCase):
    def plan(self, rec=None, current=b"original"):
        rec = rec or record()
        current_hash = None if current is None else content_hash(current)
        return plan_undo(rec, ROOT, EXERCISES, current_hash)

    def test_untouched_file_is_not_edited(self):
        plan = self.plan()
        self.assertFalse(plan.edited)
        self.assertFalse(plan.missing)
        self.assertEqual(plan.file, EXERCISES / "02. Two Pointers" / "01. Valid Palindrome.py")
        self.assertEqual(plan.folder, EXERCISES / "02. Two Pointers")

    def test_changed_content_is_edited(self):
        plan = self.plan(current=b"mudou")
        self.assertTrue(plan.edited)

    def test_missing_file(self):
        plan = self.plan(current=None)
        self.assertTrue(plan.missing)
        self.assertFalse(plan.edited)

    def test_remove_folder_follows_the_record(self):
        self.assertTrue(self.plan(record(folder_created=True)).remove_folder)
        self.assertFalse(self.plan(record(folder_created=False)).remove_folder)

    def test_refuses_paths_outside_exercises(self):
        bad = (
            "README.md",
            "../fora/01. X.py",
            "exercises/../README.md",
            "exercises/../../fora/01. X.py",
            "/etc/passwd",
            "other/02. Two Pointers/01. X.py",
        )
        for path in bad:
            with self.assertRaises(AutomationError, msg=path):
                self.plan(record(file=path))

    def test_refuses_wrong_depth(self):
        for path in ("exercises/01. X.py", "exercises/a/b/01. X.py"):
            with self.assertRaises(AutomationError, msg=path):
                self.plan(record(file=path))

    def test_refuses_non_python_files(self):
        with self.assertRaises(AutomationError):
            self.plan(record(file="exercises/02. Two Pointers/notes.txt"))


if __name__ == "__main__":
    unittest.main()
