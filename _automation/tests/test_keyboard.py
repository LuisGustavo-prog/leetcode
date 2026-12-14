import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from system import keyboard


class FakeConsole:
    """Imita o msvcrt: as teclas ficam numa fila e saem uma por vez."""

    def __init__(self, keys):
        self.keys = list(keys)

    def getwch(self):
        return self.keys.pop(0)

    def kbhit(self):
        return bool(self.keys)


class KeyboardTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(keyboard, "IDLE_SECONDS", 0.02)
        patcher.start()
        self.addCleanup(patcher.stop)

    def use_console(self, keys):
        console = FakeConsole(keys)
        patcher = mock.patch.object(keyboard, "_get_msvcrt", return_value=console)
        patcher.start()
        self.addCleanup(patcher.stop)
        return console

    def call(self, function, prompt="> "):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = function(prompt)
        return result, output.getvalue()

    def test_wait_for_enter_ignores_other_keys(self):
        console = self.use_console(list("abc") + ["\r"])
        self.call(keyboard.wait_for_enter)
        self.assertEqual(console.keys, [])

    def test_wait_for_enter_discards_pasted_lines(self):
        pasted = list("76. Minimum Window Substring") + ["\r"] + list("Hard") + ["\r"] + list("Topics\r")
        console = self.use_console(pasted)
        _, output = self.call(keyboard.wait_for_enter)
        self.assertEqual(console.keys, [])
        self.assertNotIn("Hard", output)
        self.assertNotIn("Minimum", output)

    def test_wait_for_enter_ignores_special_keys(self):
        console = self.use_console(["\xe0", "H", "\r"])
        self.call(keyboard.wait_for_enter)
        self.assertEqual(console.keys, [])

    def test_ctrl_c_cancels(self):
        self.use_console(["a", "\x03"])
        with self.assertRaises(KeyboardInterrupt):
            self.call(keyboard.wait_for_enter)

    def test_confirm_enter_means_yes(self):
        self.use_console(["\r"])
        self.assertTrue(self.call(keyboard.confirm)[0])

    def test_confirm_n_means_no(self):
        self.use_console(["N"])
        self.assertFalse(self.call(keyboard.confirm)[0])

    def test_confirm_ignores_other_keys_until_a_valid_one(self):
        console = self.use_console(list("xz1") + ["n"])
        self.assertFalse(self.call(keyboard.confirm)[0])
        self.assertEqual(console.keys, [])

    def test_confirm_discards_pasted_text_after_the_answer(self):
        console = self.use_console(["\r"] + list("Hard\rTopics\r"))
        self.assertTrue(self.call(keyboard.confirm)[0])
        self.assertEqual(console.keys, [])

    def test_fallback_uses_input_without_a_console(self):
        with mock.patch.object(keyboard, "_get_msvcrt", return_value=None):
            with mock.patch("builtins.input", return_value="") as fake_input:
                keyboard.wait_for_enter("> ")
                fake_input.assert_called_once_with("> ")
            with mock.patch("builtins.input", return_value="n"):
                self.assertFalse(keyboard.confirm("> "))
            with mock.patch("builtins.input", return_value="s"):
                self.assertTrue(keyboard.confirm("> "))

    def test_no_console_outside_windows(self):
        with mock.patch.object(keyboard.sys, "platform", "linux"):
            self.assertIsNone(keyboard._get_msvcrt())


if __name__ == "__main__":
    unittest.main()
