import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.errors import AutomationError
from core.problem_parser import parse_problem


def sample(name):
    return (HERE / "samples" / name).read_text(encoding="utf-8")


class ProblemParserTests(unittest.TestCase):
    def test_title_and_number(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        self.assertEqual((problem.number, problem.title), (567, "Permutation in String"))

    def test_page_buttons_are_removed(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        statement = "\n".join(problem.statement_lines)
        for noise in ("Solved", "Medium", "Topics", "Companies", "Hint", "Original", "Python"):
            self.assertNotIn(f"\n{noise}\n", f"\n{statement}\n")
        self.assertTrue(problem.statement_lines[0].startswith("Given two strings"))

    def test_blank_lines_are_collapsed_and_edges_trimmed(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        lines = problem.statement_lines
        self.assertTrue(lines[0] and lines[-1])
        self.assertNotIn("", [a for a, b in zip(lines, lines[1:]) if a == b == ""])

    def test_examples(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        self.assertEqual(len(problem.examples), 2)
        self.assertEqual(problem.examples[0].input_text, 's1 = "ab", s2 = "eidbaooo"')
        self.assertEqual(problem.examples[0].output_text, "true")
        self.assertEqual(problem.examples[1].output_text, "false")

    def test_page_stats_at_the_end_are_cut_and_follow_up_is_kept(self):
        problem = parse_problem(sample("two_sum.txt"))
        self.assertEqual(len(problem.examples), 3)
        self.assertTrue(problem.statement_lines[-1].startswith("Follow-up:"))
        self.assertNotIn("Accepted", problem.statement_lines)

    def test_multiline_input_is_joined_in_one_line(self):
        problem = parse_problem(sample("valid_sudoku.txt"))
        self.assertEqual(len(problem.examples), 2)
        first = problem.examples[0]
        self.assertTrue(first.input_text.startswith('board = [["5","3"'))
        self.assertNotIn("\n", first.input_text)
        self.assertEqual(first.output_text, "true")

    def test_text_without_title_still_works(self):
        text = sample("permutation_in_string.txt").split("\n", 1)[1]
        problem = parse_problem(text)
        self.assertIsNone(problem.title)
        self.assertEqual(len(problem.examples), 2)

    def test_empty_text_raises(self):
        with self.assertRaises(AutomationError):
            parse_problem("\n   \n")


if __name__ == "__main__":
    unittest.main()
