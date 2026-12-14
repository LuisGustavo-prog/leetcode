import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.code_parser import parse_starter_code
from core.errors import AutomationError


def sample(name):
    return (HERE / "samples" / name).read_text(encoding="utf-8")


def names(starter):
    return [method.name for method in starter.methods]


class CodeParserTests(unittest.TestCase):
    def test_python2_style_with_docstring(self):
        starter = parse_starter_code(sample("permutation_in_string_code.txt"))
        self.assertEqual(starter.class_name, "Solution")
        self.assertEqual(starter.main_method.name, "checkInclusion")
        self.assertEqual(starter.main_method.params, ["s1", "s2"])

    def test_python3_style_with_type_hints(self):
        starter = parse_starter_code(sample("two_sum_code.txt"))
        self.assertEqual(starter.main_method.name, "twoSum")
        self.assertEqual(starter.main_method.params, ["nums", "target"])

    def test_commas_inside_type_hints_do_not_split_params(self):
        starter = parse_starter_code(
            "class Solution:\n"
            "    def count(self, data: Dict[str, int], flag: bool = False) -> int:\n"
        )
        self.assertEqual(starter.main_method.params, ["data", "flag"])

    def test_method_without_params(self):
        starter = parse_starter_code("class Solution:\n    def run(self):\n        pass\n")
        self.assertEqual(starter.main_method.name, "run")
        self.assertEqual(starter.main_method.params, [])

    def test_all_methods_of_the_class_are_read(self):
        starter = parse_starter_code(sample("min_stack_code.txt"))
        self.assertEqual(starter.class_name, "MinStack")
        self.assertEqual(names(starter), ["__init__", "push", "pop", "top", "getMin"])
        self.assertIsNone(starter.main_method)

    def test_solution_class_with_init_has_no_main_method(self):
        starter = parse_starter_code(sample("shuffle_array_code.txt"))
        self.assertEqual(starter.class_name, "Solution")
        self.assertEqual(names(starter), ["__init__", "reset", "shuffle"])
        self.assertEqual(starter.methods[0].params, ["nums"])
        self.assertIsNone(starter.main_method)

    def test_helper_methods_before_the_main_one_are_kept(self):
        starter = parse_starter_code(
            "class Solution:\n"
            "    def helper(self, x):\n"
            "        pass\n"
            "\n"
            "    def solve(self, a, b):\n"
            "        pass\n"
        )
        self.assertEqual(names(starter), ["helper", "solve"])
        self.assertIsNone(starter.main_method)

    def test_methods_of_a_second_class_are_not_included(self):
        starter = parse_starter_code(
            "class Solution:\n"
            "    def solve(self, a):\n"
            "        pass\n"
            "\n"
            "class Other:\n"
            "    def extra(self):\n"
            "        pass\n"
        )
        self.assertEqual(names(starter), ["solve"])
        self.assertEqual(starter.main_method.name, "solve")

    def test_commented_node_definition_is_ignored(self):
        starter = parse_starter_code(
            "# Definition for singly-linked list.\n"
            "# class ListNode(object):\n"
            "#     def __init__(self, val=0, next=None):\n"
            "class Solution(object):\n"
            "    def reverseList(self, head):\n"
            "        pass\n"
        )
        self.assertEqual(starter.class_name, "Solution")
        self.assertEqual(names(starter), ["reverseList"])
        self.assertTrue(starter.uses_nodes)

    def test_code_without_class_keeps_raw_text(self):
        starter = parse_starter_code("def solve(a, b):\n    pass\n")
        self.assertIsNone(starter.class_name)
        self.assertEqual(starter.methods, [])

    def test_node_types_are_detected(self):
        starter = parse_starter_code(
            "class Solution:\n"
            "    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:\n"
        )
        self.assertTrue(starter.uses_nodes)

    def test_text_that_is_not_code_raises(self):
        with self.assertRaises(AutomationError):
            parse_starter_code("Given two strings s1 and s2, return true")


if __name__ == "__main__":
    unittest.main()
