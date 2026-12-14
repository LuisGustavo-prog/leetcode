import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from core.errors import AutomationError
from core.readme_reader import find_exercise, read_exercises

README = HERE / "samples" / "README_sample.md"


class ReadmeReaderTests(unittest.TestCase):
    def setUp(self):
        self.exercises = read_exercises(README)

    def test_reads_the_eleven_sections(self):
        numbers = {exercise.section_number for exercise in self.exercises}
        self.assertEqual(numbers, set(range(1, 12)))

    def test_position_is_the_order_inside_the_section(self):
        exercise = find_exercise(self.exercises, "Permutation in String")
        self.assertEqual(
            (exercise.section_number, exercise.section_name, exercise.position),
            (3, "Sliding Window", 4),
        )

    def test_leetcode_title_with_dash_matches_readme_title(self):
        exercise = find_exercise(self.exercises, "Two Sum II - Input Array Is Sorted")
        self.assertEqual(exercise.title, "Two Sum II (Input Array Is Sorted)")
        self.assertEqual((exercise.section_number, exercise.position), (2, 2))

    def test_heap_section_name_has_no_slash(self):
        exercise = find_exercise(self.exercises, "Task Scheduler")
        self.assertEqual(exercise.section_name, "Heap & Priority Queue")

    def test_unknown_title_raises_and_suggests_similar(self):
        with self.assertRaises(AutomationError) as context:
            find_exercise(self.exercises, "Permutation in Strings")
        self.assertIn("Permutation in String", str(context.exception))


if __name__ == "__main__":
    unittest.main()
