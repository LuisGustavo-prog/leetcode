import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.code_parser import Method, StarterCode, parse_starter_code
from core.done_reader import read_done
from core.file_builder import build_file
from core.problem_parser import Example, Problem, parse_problem


def sample(name):
    return (HERE / "samples" / name).read_text(encoding="utf-8")


class FileBuilderTests(unittest.TestCase):
    def test_permutation_in_string_matches_expected_file(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        starter = parse_starter_code(sample("permutation_in_string_code.txt"))
        result = build_file(problem, starter)
        self.assertEqual(result.content, sample("permutation_in_string_expected.txt"))
        self.assertEqual(result.warnings, [])

    def test_two_sum_prints_use_named_arguments_with_commas_inside_lists(self):
        problem = parse_problem(sample("two_sum.txt"))
        starter = parse_starter_code(sample("two_sum_code.txt"))
        content = build_file(problem, starter).content
        self.assertIn("print(sol.twoSum(nums = [2,7,11,15], target = 9)) # Output: [0,1]", content)
        self.assertIn("class Solution(object):\n    def twoSum(self, nums, target):\n        pass", content)

    def test_multiline_input_becomes_a_valid_single_line_print(self):
        problem = parse_problem(sample("valid_sudoku.txt"))
        starter = parse_starter_code(sample("valid_sudoku_code.txt"))
        result = build_file(problem, starter)
        compile(result.content, "generated", "exec")
        self.assertEqual(result.warnings, [])

    def test_invalid_input_is_commented_out_with_a_warning(self):
        problem = Problem(1, "X", ["Statement"], [Example("nums = [1,2", "3")])
        starter = StarterCode("Solution", [Method("solve", ["nums"])], "", False)
        result = build_file(problem, starter)
        self.assertIn("# print(sol.solve(nums = [1,2)) # Output: 3", result.content)
        self.assertEqual(len(result.warnings), 1)
        compile(result.content, "generated", "exec")

    def test_curly_quotes_in_input_are_normalized(self):
        problem = Problem(1, "X", ["Statement"], [Example("s = “abc”", "true")])
        starter = StarterCode("Solution", [Method("solve", ["s"])], "", False)
        content = build_file(problem, starter).content
        self.assertIn('print(sol.solve(s = "abc")) # Output: true', content)

    def test_design_problem_gets_the_full_class_skeleton_and_a_warning(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        starter = parse_starter_code(sample("min_stack_code.txt"))
        result = build_file(problem, starter)
        expected_class = (
            "class MinStack(object):\n"
            "    def __init__(self):\n        pass\n\n"
            "    def push(self, val):\n        pass\n\n"
            "    def pop(self):\n        pass\n\n"
            "    def top(self):\n        pass\n\n"
            "    def getMin(self):\n        pass\n"
        )
        self.assertTrue(result.content.endswith(expected_class + "\nDONE = False\n"))
        self.assertNotIn("sol = Solution()", result.content)
        self.assertEqual(len(result.warnings), 1)
        compile(result.content, "generated", "exec")

    def test_solution_class_with_init_keeps_every_method(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        starter = parse_starter_code(sample("shuffle_array_code.txt"))
        result = build_file(problem, starter)
        self.assertIn("class Solution(object):\n    def __init__(self, nums):", result.content)
        self.assertIn("    def reset(self):", result.content)
        self.assertIn("    def shuffle(self):", result.content)
        self.assertNotIn("sol = Solution()", result.content)
        self.assertEqual(len(result.warnings), 1)

    def test_helper_method_before_the_main_one_is_not_lost(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        starter = parse_starter_code(
            "class Solution:\n"
            "    def helper(self, x):\n        pass\n\n"
            "    def solve(self, a, b):\n        pass\n"
        )
        content = build_file(problem, starter).content
        self.assertIn("    def helper(self, x):", content)
        self.assertIn("    def solve(self, a, b):", content)

    def test_code_without_class_is_copied_as_it_came(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        starter = parse_starter_code("def solve(a, b):\n    pass\n")
        result = build_file(problem, starter)
        self.assertIn("def solve(a, b):", result.content)
        self.assertEqual(len(result.warnings), 1)

    def test_every_kind_of_file_ends_with_a_blank_line_and_done_false(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        codes = [
            sample("permutation_in_string_code.txt"),  # problema comum, com prints
            sample("min_stack_code.txt"),  # design, só o esqueleto
            "def solve(a, b):\n    pass\n",  # sem classe, copiado como veio
        ]
        for code in codes:
            with self.subTest(code=code[:25]):
                content = build_file(problem, parse_starter_code(code)).content
                self.assertTrue(content.endswith("\n\nDONE = False\n"))
                self.assertFalse(content.endswith("\n\n\nDONE = False\n"))
                self.assertIs(read_done(content), False)

    def test_node_warning(self):
        problem = parse_problem(sample("permutation_in_string.txt"))
        starter = StarterCode("Solution", [Method("reverseList", ["head"])], "", True)
        warnings = build_file(problem, starter).warnings
        self.assertTrue(any("ListNode" in warning for warning in warnings))


if __name__ == "__main__":
    unittest.main()
