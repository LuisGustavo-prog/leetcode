import contextlib
import io
import json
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
from system.history_file import read_history
from undo import run_undo


def sample(name):
    return (HERE / "samples" / name).read_text(encoding="utf-8")


class UndoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.exercises = self.root / "exercises"
        self.history = self.root / "data" / "history.json"
        shutil.copy(HERE / "samples" / "README_sample.md", self.root / "README.md")
        self.folder = self.exercises / "03. Sliding Window"
        self.file = self.folder / "04. Permutation in String.py"

    def tearDown(self):
        self.temp.cleanup()

    def create(self, confirm=True, text=None, code=None):
        texts = iter(
            [
                text or sample("permutation_in_string.txt"),
                code or sample("permutation_in_string_code.txt"),
            ]
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            return run(
                self.root,
                lambda _m: next(texts),
                lambda _p: "",
                lambda _p: confirm,
                lambda _f: None,
                self.history,
            )

    def undo(self, answer=True):
        self.asked = []

        def confirm(prompt):
            self.asked.append(prompt)
            return answer

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            done = run_undo(self.root, self.exercises, self.history, confirm)
        return done, out.getvalue()

    def test_creation_writes_the_history(self):
        self.create()
        record = read_history(self.history)
        self.assertEqual(record.file, "exercises/03. Sliding Window/04. Permutation in String.py")
        self.assertTrue(record.folder_created)

    def test_undo_removes_file_and_the_folder_created_with_it(self):
        self.create()
        done, out = self.undo()
        self.assertTrue(done)
        self.assertFalse(self.file.exists())
        self.assertFalse(self.folder.exists())
        self.assertTrue(self.exercises.is_dir())
        self.assertIn("Apagado:", out)
        self.assertIn("Pasta removida:", out)

    def test_undo_overwrites_the_history_instead_of_deleting_it(self):
        self.create()
        self.undo()
        self.assertTrue(self.history.exists())
        self.assertEqual(json.loads(self.history.read_text(encoding="utf-8")), {})
        self.assertIsNone(read_history(self.history))

    def test_nothing_to_undo_after_an_undo(self):
        self.create()
        self.undo()
        done, out = self.undo()
        self.assertFalse(done)
        self.assertIn("Nada para desfazer", out)
        self.assertEqual(len(self.asked), 0)

    def test_nothing_to_undo_without_history(self):
        done, out = self.undo()
        self.assertFalse(done)
        self.assertIn("Nada para desfazer", out)

    def test_cancel_keeps_everything(self):
        self.create()
        done, out = self.undo(answer=False)
        self.assertFalse(done)
        self.assertTrue(self.file.exists())
        self.assertTrue(self.history.exists())
        self.assertIn("Cancelado", out)

    def test_confirmation_is_always_asked(self):
        self.create()
        self.undo()
        self.assertEqual(len(self.asked), 1)

    def test_untouched_file_has_no_edit_warning(self):
        self.create()
        _, out = self.undo()
        self.assertNotIn("editado", out)

    def test_edited_file_shows_the_warning_and_still_asks(self):
        self.create()
        with open(self.file, "a", encoding="utf-8") as handle:
            handle.write("# minha solução\n")
        done, out = self.undo()
        self.assertTrue(done)
        self.assertIn("foi editado", out)
        self.assertEqual(len(self.asked), 1)
        self.assertFalse(self.file.exists())

    def test_edited_file_cancel_keeps_the_code(self):
        self.create()
        with open(self.file, "a", encoding="utf-8") as handle:
            handle.write("# minha solução\n")
        self.undo(answer=False)
        self.assertIn("# minha solução", self.file.read_text(encoding="utf-8"))

    def test_existing_folder_is_kept(self):
        self.folder.mkdir(parents=True)
        (self.folder / "01. Other.py").write_text("x", encoding="utf-8")
        self.create()
        self.assertFalse(read_history(self.history).folder_created)
        self.undo()
        self.assertFalse(self.file.exists())
        self.assertTrue((self.folder / "01. Other.py").exists())

    def test_folder_created_but_not_empty_is_kept(self):
        self.create()
        (self.folder / "extra.py").write_text("x", encoding="utf-8")
        _, out = self.undo()
        self.assertFalse(self.file.exists())
        self.assertTrue((self.folder / "extra.py").exists())
        self.assertIn("foi mantida", out)

    def test_missing_file_only_clears_the_history(self):
        self.create()
        self.file.unlink()
        done, out = self.undo()
        self.assertFalse(done)
        self.assertEqual(len(self.asked), 0)
        self.assertIn("já não existe", out)
        self.assertIsNone(read_history(self.history))
        self.assertTrue(self.history.exists())
        self.assertFalse(self.folder.exists())

    def test_cancelled_creation_does_not_touch_the_history(self):
        self.create()
        old = self.history.read_bytes()
        other = sample("permutation_in_string.txt").replace(
            "567. Permutation in String", "200. Number of Islands"
        )
        self.create(confirm=False, text=other)
        self.assertEqual(self.history.read_bytes(), old)

    def test_new_creation_replaces_the_history(self):
        self.create()
        second = sample("permutation_in_string.txt").replace(
            "567. Permutation in String", "200. Number of Islands"
        )
        self.create(text=second)
        self.assertEqual(
            read_history(self.history).file,
            "exercises/10. Graphs/01. Number of Islands.py",
        )
        self.undo()
        self.assertTrue(self.file.exists())
        self.assertFalse((self.exercises / "10. Graphs").exists())

    def test_undo_only_goes_back_one_step(self):
        self.create()
        second = sample("permutation_in_string.txt").replace(
            "567. Permutation in String", "200. Number of Islands"
        )
        self.create(text=second)
        self.undo()
        done, out = self.undo()
        self.assertFalse(done)
        self.assertIn("Nada para desfazer", out)

    def test_readme_is_never_changed(self):
        before = (self.root / "README.md").read_bytes()
        self.create()
        self.undo()
        self.assertEqual((self.root / "README.md").read_bytes(), before)

    def test_tampered_history_outside_exercises_deletes_nothing(self):
        victim = self.root / "README.md"
        self.history.parent.mkdir(parents=True)
        self.history.write_text(
            '{"file": "README.md", "folder_created": false, "sha256": "abc"}',
            encoding="utf-8",
        )
        with self.assertRaises(AutomationError):
            self.undo()
        self.assertTrue(victim.exists())
        self.assertTrue(self.history.exists())

    def test_corrupt_history_gives_a_clear_error(self):
        self.history.parent.mkdir(parents=True)
        self.history.write_text("{nao é json", encoding="utf-8")
        with self.assertRaises(AutomationError) as context:
            self.undo()
        self.assertIn("history.json", str(context.exception))

    def test_data_folder_is_created_when_missing(self):
        self.assertFalse(self.history.parent.exists())
        self.create()
        self.assertTrue(self.history.is_file())

    def test_same_file_is_reused_across_creations_and_undos(self):
        self.create()
        self.undo()
        self.create()
        self.assertEqual(read_history(self.history).file, "exercises/03. Sliding Window/04. Permutation in String.py")
        done, _ = self.undo()
        self.assertTrue(done)
        self.assertFalse(self.file.exists())
        self.assertEqual(sorted(path.name for path in self.history.parent.iterdir()), ["history.json"])

    def test_empty_or_blank_history_means_nothing_to_undo(self):
        self.history.parent.mkdir(parents=True)
        for text in ("", "  \n", "{}", "{}\n"):
            self.history.write_text(text, encoding="utf-8")
            done, out = self.undo()
            self.assertFalse(done, msg=repr(text))
            self.assertIn("Nada para desfazer", out)

    def test_run_without_history_path_records_nothing(self):
        texts = iter([sample("permutation_in_string.txt"), sample("permutation_in_string_code.txt")])
        with contextlib.redirect_stdout(io.StringIO()):
            run(self.root, lambda _m: next(texts), lambda _p: "", lambda _p: True, lambda _f: None)
        self.assertFalse(self.history.exists())


if __name__ == "__main__":
    unittest.main()
