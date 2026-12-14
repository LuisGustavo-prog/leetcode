import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.done_reader import read_done, title_from_filename
from core.errors import AutomationError


class ReadDoneTests(unittest.TestCase):
    def test_false_and_true(self):
        self.assertIs(read_done("x = 1\n\nDONE = False\n"), False)
        self.assertIs(read_done("x = 1\n\nDONE = True\n"), True)

    def test_missing_constant_returns_none(self):
        self.assertIsNone(read_done("print('oi')\n"))

    def test_last_assignment_wins(self):
        self.assertIs(read_done("DONE = False\nDONE = True\n"), True)

    def test_annotated_assignment(self):
        self.assertIs(read_done("DONE: bool = True\n"), True)

    def test_works_with_crlf(self):
        self.assertIs(read_done("print(1)\r\n\r\nDONE = True\r\n"), True)

    def test_mention_in_comment_or_string_is_not_a_constant(self):
        source = '# DONE = True\ntext = "DONE = True"\n'
        self.assertIsNone(read_done(source))

    def test_done_inside_a_function_is_ignored(self):
        source = "def f():\n    DONE = True\n    return DONE\n"
        self.assertIsNone(read_done(source))

    def test_never_runs_the_code(self):
        source = "raise RuntimeError('não pode rodar')\nDONE = True\n"
        self.assertIs(read_done(source), True)

    def test_value_that_is_not_a_bool_is_an_error(self):
        for source in ("DONE = 1\n", "DONE = 'True'\n", "DONE = None\n", "DONE = flag\n"):
            with self.subTest(source=source):
                with self.assertRaises(AutomationError) as context:
                    read_done(source)
                self.assertIn("True ou False", str(context.exception))

    def test_syntax_error_is_reported_with_the_line(self):
        with self.assertRaises(AutomationError) as context:
            read_done("x = (1,\nDONE = True\n")
        self.assertIn("erro de sintaxe", str(context.exception))


class TitleFromFilenameTests(unittest.TestCase):
    def test_removes_number_and_extension(self):
        self.assertEqual(title_from_filename("04. Permutation in String.py"), "Permutation in String")

    def test_keeps_numbers_that_belong_to_the_title(self):
        self.assertEqual(title_from_filename("03. 3Sum.py"), "3Sum")
        self.assertEqual(title_from_filename("02. Search a 2D Matrix.py"), "Search a 2D Matrix")

    def test_title_with_parentheses_and_dots(self):
        name = "02. Two Sum II (Input Array Is Sorted).py"
        self.assertEqual(title_from_filename(name), "Two Sum II (Input Array Is Sorted)")


if __name__ == "__main__":
    unittest.main()
