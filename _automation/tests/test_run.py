import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.errors import AutomationError
from main import run


def sample(name):
    return (HERE / "samples" / name).read_text(encoding="utf-8")


class RunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copy(HERE / "samples" / "README_sample.md", self.root / "README.md")
        self.asked = 0
        self.opened = []

    def tearDown(self):
        self.temp.cleanup()

    def make_inputs(self, texts, names=(), confirms=(True,)):
        texts = iter(texts)
        names = iter(names)
        confirms = iter(confirms)

        def get_text(_message):
            self.asked += 1
            return next(texts)

        return get_text, lambda _prompt: next(names), lambda _prompt: next(confirms)

    def run_flow(self, texts, names=(), confirms=(True,)):
        get_text, ask, confirm = self.make_inputs(texts, names, confirms)
        return run(self.root, get_text, ask, confirm, self.opened.append)

    def permutation_texts(self):
        return [sample("permutation_in_string.txt"), sample("permutation_in_string_code.txt")]

    def test_creates_numbered_folder_and_file(self):
        file = self.run_flow(self.permutation_texts())
        expected = (
            self.root / "exercises" / "03. Sliding Window" / "04. Permutation in String.py"
        )
        self.assertEqual(file, expected)
        self.assertEqual(self.opened, [expected])

    def test_nothing_is_created_outside_the_exercises_folder(self):
        self.run_flow(self.permutation_texts())
        created = {path.name for path in self.root.iterdir()}
        self.assertEqual(created, {"README.md", "exercises"})

    def test_exercises_folder_is_created_when_missing(self):
        self.assertFalse((self.root / "exercises").exists())
        self.run_flow(self.permutation_texts())
        self.assertTrue((self.root / "exercises").is_dir())

    def test_file_uses_crlf_line_endings(self):
        file = self.run_flow(self.permutation_texts())
        data = file.read_bytes()
        self.assertIn(b"\r\n", data)
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))

    def test_cancel_creates_nothing(self):
        result = self.run_flow(self.permutation_texts(), confirms=(False,))
        self.assertIsNone(result)
        self.assertFalse((self.root / "exercises").exists())

    def test_existing_file_stops_before_asking_for_the_code(self):
        self.run_flow(self.permutation_texts())
        self.asked = 0
        with self.assertRaises(AutomationError) as context:
            self.run_flow(self.permutation_texts())
        self.assertIn("já existe", str(context.exception))
        self.assertEqual(self.asked, 1)

    def test_unknown_title_creates_nothing(self):
        text = sample("permutation_in_string.txt").replace("Permutation in String", "Something Else", 1)
        with self.assertRaises(AutomationError):
            self.run_flow([text, sample("permutation_in_string_code.txt")])
        self.assertFalse((self.root / "exercises").exists())

    def test_missing_title_asks_for_the_name(self):
        text = sample("permutation_in_string.txt").split("\n", 1)[1]
        file = self.run_flow(
            [text, sample("permutation_in_string_code.txt")],
            names=("Permutation in String",),
        )
        self.assertEqual(file.name, "04. Permutation in String.py")

    def test_two_digit_sections_keep_their_number(self):
        text = sample("permutation_in_string.txt").replace(
            "567. Permutation in String", "200. Number of Islands"
        )
        file = self.run_flow([text, sample("permutation_in_string_code.txt")])
        self.assertEqual(file.parent.name, "10. Graphs")
        self.assertEqual(file.name, "01. Number of Islands.py")

    def test_swapped_copies_give_a_clear_error(self):
        with self.assertRaises(AutomationError) as context:
            self.run_flow([sample("permutation_in_string.txt")] * 2)
        self.assertIn("não parece código", str(context.exception))
        self.assertFalse((self.root / "exercises").exists())


if __name__ == "__main__":
    unittest.main()
