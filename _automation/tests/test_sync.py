import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.errors import AutomationError
from sync import run_sync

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
)


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.readme = self.root / "README.md"
        self.readme.write_bytes(README.encode("utf-8"))
        self.exercises = self.root / "exercises"
        self.asked = []

    def tearDown(self):
        self.temp.cleanup()

    def add(self, folder, name, content):
        path = self.exercises / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.replace("\n", "\r\n").encode("utf-8"))
        return path

    def sync(self, answer=True, announce_idle=False):
        def confirm(prompt):
            self.asked.append(prompt)
            return answer

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            count = run_sync(self.root, self.exercises, confirm, announce_idle)
        return count, out.getvalue()

    def readme_text(self):
        return self.readme.read_bytes().decode("utf-8")

    def test_done_true_marks_the_readme(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "print(1)\n\nDONE = True\n")
        count, out = self.sync()
        self.assertEqual(count, 1)
        self.assertEqual(self.readme_text(), README.replace("- [ ] Valid Anagram", "- [x] Valid Anagram"))
        self.assertIn("marcar [x]: Valid Anagram", out)
        self.assertIn("README atualizado", out)

    def test_done_false_unmarks_the_readme(self):
        self.add("01. Array & Hashing", "01. Contains Duplicate.py", "DONE = False\n")
        count, out = self.sync()
        self.assertEqual(count, 1)
        self.assertEqual(self.readme_text(), README.replace("- [x] Contains Duplicate", "- [ ] Contains Duplicate"))
        self.assertIn("desmarcar [ ]: Contains Duplicate", out)

    def test_cancel_leaves_the_readme_untouched(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = True\n")
        count, out = self.sync(answer=False)
        self.assertEqual(count, 0)
        self.assertEqual(self.readme_text(), README)
        self.assertIn("não foi alterado", out)

    def test_old_files_without_the_constant_are_ignored(self):
        self.add("01. Array & Hashing", "01. Contains Duplicate.py", "print('antigo')\n")
        count, out = self.sync()
        self.assertEqual(count, 0)
        self.assertEqual(self.readme_text(), README)
        self.assertEqual(out, "")
        self.assertEqual(self.asked, [])

    def test_nothing_to_do_is_silent_unless_announced(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = False\n")
        self.assertEqual(self.sync()[1], "")
        count, out = self.sync(announce_idle=True)
        self.assertEqual(count, 0)
        self.assertIn("em dia", out)
        self.assertEqual(self.asked, [])

    def test_missing_exercises_folder_is_fine(self):
        count, out = self.sync(announce_idle=True)
        self.assertEqual(count, 0)
        self.assertIn("em dia", out)

    def test_syntax_error_in_one_file_does_not_block_the_others(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = True\n")
        self.add("01. Array & Hashing", "03. Two Sum.py", "def broken(:\n    pass\nDONE = True\n")
        count, out = self.sync()
        self.assertEqual(count, 1)
        self.assertIn("Aviso: exercises/01. Array & Hashing/03. Two Sum.py", out)
        self.assertIn("erro de sintaxe", out)
        self.assertIn("- [x] Valid Anagram", self.readme_text())
        self.assertIn("- [ ] Two Sum", self.readme_text())

    def test_done_that_is_not_a_bool_gives_a_warning(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = 'sim'\n")
        count, out = self.sync()
        self.assertEqual(count, 0)
        self.assertIn("True ou False", out)

    def test_file_not_in_the_readme_gives_a_warning(self):
        self.add("01. Array & Hashing", "09. Not Listed.py", "DONE = True\n")
        count, out = self.sync()
        self.assertEqual(count, 0)
        self.assertIn('"Not Listed" não está no README', out)

    def test_two_files_with_the_same_title_warn_and_use_the_first(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = True\n")
        self.add("02. Two Pointers", "05. Valid Anagram.py", "DONE = False\n")
        count, out = self.sync()
        self.assertEqual(count, 1)
        self.assertIn("Dois arquivos", out)
        self.assertIn("- [x] Valid Anagram", self.readme_text())

    def test_crlf_and_bom_of_the_readme_are_preserved(self):
        self.readme.write_bytes(b"\xef\xbb\xbf" + README.encode("utf-8"))
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = True\n")
        self.sync()
        data = self.readme.read_bytes()
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        expected = README.replace("- [ ] Valid Anagram", "- [x] Valid Anagram").encode("utf-8")
        self.assertEqual(data, b"\xef\xbb\xbf" + expected)

    def test_no_temp_file_is_left_behind(self):
        self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = True\n")
        self.sync()
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["README.md", "exercises"])

    def test_exercise_file_is_not_executed(self):
        marker = self.root / "executed.txt"
        code = f"open(r'{marker}', 'w').write('x')\n\nDONE = True\n"
        self.add("01. Array & Hashing", "02. Valid Anagram.py", code)
        self.sync()
        self.assertFalse(marker.exists())

    def test_missing_readme_raises_a_clear_error(self):
        self.readme.unlink()
        with self.assertRaises(AutomationError) as context:
            self.sync()
        self.assertIn("README", str(context.exception))

    def test_exercise_files_are_never_modified(self):
        path = self.add("01. Array & Hashing", "02. Valid Anagram.py", "DONE = True\n")
        before = path.read_bytes()
        self.sync()
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
