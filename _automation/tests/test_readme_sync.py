import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.readme_reader import parse_items
from core.readme_sync import FileStatus, plan_changes, set_marks, status_key

README = (
    "# Logic\r\n"
    "\r\n"
    "## 1. Array & Hashing\r\n"
    "\r\n"
    "- [x] Contains Duplicate\r\n"
    "- [ ] Valid Anagram\r\n"
    "- [ ] Two Sum\r\n"
    "\r\n"
    "## 2. Two Pointers\r\n"
    "\r\n"
    "- [ ] Valid Palindrome\r\n"
    "- [X] 3Sum\r\n"
)


def status(title, done):
    return FileStatus(title, done, f"exercises/x/{title}.py")


def statuses(*pairs):
    return {status_key(title): status(title, done) for title, done in pairs}


class ParseItemsTests(unittest.TestCase):
    def test_items_carry_checkbox_state_and_position(self):
        items = parse_items(README)
        summary = [
            (i.exercise.section_number, i.exercise.position, i.exercise.title, i.checked)
            for i in items
        ]
        self.assertEqual(
            summary,
            [
                (1, 1, "Contains Duplicate", True),
                (1, 2, "Valid Anagram", False),
                (1, 3, "Two Sum", False),
                (2, 1, "Valid Palindrome", False),
                (2, 2, "3Sum", True),
            ],
        )

    def test_mark_column_points_inside_the_brackets(self):
        lines = README.splitlines(keepends=True)
        for item in parse_items(README):
            self.assertIn(lines[item.line_index][item.mark_column], "xX ")


class PlanChangesTests(unittest.TestCase):
    def setUp(self):
        self.items = parse_items(README)

    def plan(self, *pairs):
        return plan_changes(self.items, statuses(*pairs))

    def titles(self, plan):
        return [(c.item.exercise.title, c.checked) for c in plan.changes]

    def test_true_marks_and_false_unmarks(self):
        plan = self.plan(("Valid Anagram", True), ("Contains Duplicate", False))
        self.assertEqual(
            self.titles(plan), [("Contains Duplicate", False), ("Valid Anagram", True)]
        )

    def test_already_in_sync_has_no_changes(self):
        plan = self.plan(("Contains Duplicate", True), ("Valid Anagram", False))
        self.assertEqual(plan.changes, [])
        self.assertEqual(plan.warnings, [])

    def test_exercises_without_a_file_are_never_touched(self):
        plan = self.plan(("Valid Anagram", True))
        self.assertEqual(self.titles(plan), [("Valid Anagram", True)])

    def test_matches_by_title_ignoring_case_and_symbols(self):
        plan = self.plan(("two sum", True))
        self.assertEqual(self.titles(plan), [("Two Sum", True)])

    def test_file_with_title_missing_in_the_readme_gives_a_warning(self):
        plan = self.plan(("Something Else", True))
        self.assertEqual(plan.changes, [])
        self.assertEqual(len(plan.warnings), 1)
        self.assertIn("Something Else", plan.warnings[0])


class SetMarksTests(unittest.TestCase):
    def test_only_the_bracket_character_changes(self):
        items = parse_items(README)
        plan = plan_changes(
            items, statuses(("Valid Anagram", True), ("3Sum", False))
        )
        result = set_marks(README, plan.changes)
        expected = README.replace("- [ ] Valid Anagram", "- [x] Valid Anagram").replace(
            "- [X] 3Sum", "- [ ] 3Sum"
        )
        self.assertEqual(result, expected)

    def test_keeps_crlf_and_everything_else_byte_for_byte(self):
        items = parse_items(README)
        plan = plan_changes(items, statuses(("Two Sum", True)))
        result = set_marks(README, plan.changes)
        self.assertEqual(result.count("\r\n"), README.count("\r\n"))
        self.assertNotIn("\n", result.replace("\r\n", ""))
        self.assertEqual(len(result), len(README))

    def test_no_changes_returns_the_same_text(self):
        self.assertEqual(set_marks(README, []), README)


if __name__ == "__main__":
    unittest.main()
