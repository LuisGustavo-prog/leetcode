# _automation

A Python tool that creates the file for a LeetCode exercise, already in the repository's standard format. Instead of building everything by hand, you copy the problem statement and the starter code from LeetCode, and the script generates the numbered file in the right folder, with the statement as comments and the examples ready to run. It also keeps the progress checkboxes of the root `README.md` in sync with the exercises you finished, and can undo the last file it created.

The script only uses the Python standard library, so there is nothing to install.

## How to use

From the repository root, run it in one of these ways:

```
start.bat
```

(Windows only)

```
python _automation/main.py
```

The flow has two steps:

1. **Step 1/2:** on LeetCode, copy the **problem description**, starting with the title (e.g. `567. Permutation in String`), then press Enter in the terminal.
2. **Step 2/2:** click the LeetCode code editor, press `Ctrl+A` and `Ctrl+C` to copy the **starter code**, then press Enter in the terminal.

Before step 1, `start.bat` also runs the [sync](#marking-exercises-as-done). If an exercise was marked as done and the README is not up to date yet, it shows the pending changes and asks for confirmation. When there is nothing to update, it stays silent and goes straight to step 1.

The script shows a summary (problem, method, number of examples and the file path) and asks for confirmation. Press Enter to create the file or `n` to cancel. Once created, the file opens in VS Code.

At these prompts the tool only waits for a single key (Enter, or `n` on the confirmation). Anything typed or pasted in the terminal is ignored, so there is no need to paste anything: the text is always read from the clipboard.

## What it generates

The file goes into the topic folder inside `exercises/`, and both the folder and the file get a two-digit number, following the order of the `README.md` in the repository root. The `exercises/` folder is created automatically if it does not exist.

```
exercises/
└── 02. Two Pointers/
    └── 01. Valid Palindrome.py
```

The folder name is the `EXERCISES_DIR` constant in `settings.py`.

File content (example with 567. Permutation in String):

```python
# Given two strings s1 and s2, return true if s2 contains a permutation of s1, or false otherwise.

# Example 1:

# Input: s1 = "ab", s2 = "eidbaooo"
# Output: true

# Constraints:

# 1 <= s1.length, s2.length <= 104

class Solution(object):
    def checkInclusion(self, s1, s2):
        pass

sol = Solution()
print(sol.checkInclusion(s1 = "ab", s2 = "eidbaooo")) # Output: true

DONE = False
```

The statement becomes a comment at the top, the `Solution` class comes with `pass`, and each example becomes a `print` with named arguments and the expected result in `# Output:`. The file always ends with a blank line and `DONE = False`.

## Marking exercises as done

When you finish an exercise, change its last line to `DONE = True`. The sync then ticks the matching checkbox in the root `README.md`:

```
sync.bat
```

```
python _automation/sync.py
```

It also runs by itself at the start of `start.bat`, so in practice you only change `False` to `True` and keep going. The sync lists what it is going to change and asks for confirmation (Enter to update, `n` to skip). If everything is already up to date, `sync.bat` says so and `start.bat` says nothing.

Rules:

- **The file decides, when it has the constant.** `DONE = True` ticks `[x]` and `DONE = False` unticks `[ ]`.
- **Matched by title.** The title in the file name (`04. Permutation in String.py`) is compared with the README title, ignoring case, spaces and symbols. The numbers in the names are not used for this, so reordering the README does not break anything.
- **The code is never run.** The `DONE` line is only read (with `ast`), so the `print`s and the unfinished code of the exercises do not execute.
- **Minimal edit.** Only the character inside the brackets changes. Line endings (CRLF), the encoding and the rest of the README stay exactly as they were.
- **Warnings instead of failures.** A file with a syntax error, a `DONE` that is not `True`/`False`, a title that is not in the README or two files with the same title are reported with an `Aviso:` line and skipped. The other files are still processed.

## Undoing the last creation

If you created the wrong exercise, undo it with:

```
undo.bat
```

```
python _automation/undo.py
```

It only undoes the **last** creation made by the tool, one step back. It deletes the exercise file and, if the topic folder was created together with it, that folder too (only when it is empty). The root `README.md` is never changed.

It always shows what it is going to delete and asks for confirmation (Enter to delete, `n` to cancel). If the file was edited after it was created, it adds a warning that what you wrote in it will be lost, and still asks.

Rules:

- **History file.** Each creation writes `_automation/data/history.json` with the file path, whether the topic folder was created together, and a hash (SHA-256) of the original content. The file is never deleted: a new creation overwrites it, a cancelled one does not touch it, and a successful undo overwrites it with `{}`. The `data/` folder is created automatically and is in `.gitignore`.
- **The hash detects edits.** The file is compared with the hash saved at creation. Any change, even a single space, counts as edited.
- **Folders are protected.** A folder that already existed before the creation is never removed. A folder created together with the file is only removed if it is empty, using `rmdir`, never a recursive delete.
- **Only exercises.** The path in the history must be `exercises/<folder>/<file>.py`. Anything else (for example a hand-edited `history.json` pointing to the README) is refused and nothing is deleted.
- **Ticked checkboxes stay.** The undo does not revert a `[x]` already placed by the sync. If you ticked it and then undid the file, untick it by hand.
- **Nothing to undo.** Without a history, or when it is empty (`{}`, as left by an undo), it only prints `Nada para desfazer.`. A missing or blank file counts the same way. If the file was already deleted by hand, it clears the history and removes the empty folder the tool created.

## How the script finds the folder and the number

The tool reads the `README.md` in the repository root. The only thing it ever changes in it is the checkbox of an exercise, through the sync. The expected format is:

```markdown
## 1. Array & Hashing

- [ ] Contains Duplicate
- [x] Two Sum

## 2. Two Pointers

- [ ] Valid Palindrome
```

- Each `## N. Name` section becomes a folder `0N. Name`.
- Each `- [ ] Title` item becomes a file `0X. Title.py`, where X is the item's position inside the section.
- The LeetCode title is compared with the README title ignoring case, spaces and symbols. If no match is found, the script suggests the closest titles.
- Section and exercise titles cannot contain characters that Windows does not accept (`< > : " / \ | ? *`). That is why, for example, "Heap / Priority Queue" became "Heap & Priority Queue" in the README.

## Structure

```
_automation/
├── main.py              entry point: runs the sync, then the create-exercise flow
├── sync.py              entry point of the sync (also called by main.py)
├── undo.py              entry point of the undo (deletes the last created file)
├── settings.py          ROOT, EXERCISES_DIR, DATA_DIR and HISTORY_PATH
├── data/                state files, created on demand (ignored by git)
│   └── history.json       last creation, written by main.py, overwritten by the undo
├── core/                logic, does not touch the computer
│   ├── errors.py          the tool's standard error (AutomationError)
│   ├── readme_reader.py   reads the README: folder, position and checkbox of each exercise
│   ├── readme_sync.py     decides which checkboxes change and edits the README text
│   ├── done_reader.py     reads the DONE constant of an exercise (without running it)
│   ├── problem_parser.py  extracts title, statement and examples from the copied text
│   ├── code_parser.py     reads the Solution class and its methods
│   ├── file_builder.py    builds the final file content (ends with DONE = False)
│   └── undo_plan.py       decides what the undo deletes and validates the history
├── system/              parts that interact with the computer
│   ├── clipboard.py       reads the clipboard (tkinter)
│   ├── keyboard.py        waits for Enter or Y/N and ignores typed or pasted text
│   ├── writer.py          validates names, creates and removes folder and file, opens VS Code
│   ├── history_file.py    reads and writes data/history.json, hashes a file
│   ├── scanner.py         goes through exercises/ and reads the DONE of each file
│   └── readme_file.py     reads and writes the README keeping CRLF and encoding
└── tests/               automated tests and sample texts (samples/)
```

## Tests

From the `_automation` folder:

```
python -m unittest discover -s tests -t .
```

## Requirements and limitations

- Python 3.9 or newer, with `tkinter` installed (it already comes with Python on Windows and macOS; on Linux you may need to install the `python3-tk` package).
- No scraping of LeetCode. The text always comes from the clipboard, copied by you.
- If the exercise file already exists, the tool stops with an error and does not overwrite anything.
- The sync never edits the exercise files, only the README.
- The undo only goes back one step and does not revert README checkboxes.
- The Enter-only input works in Windows terminals. On other systems it falls back to the regular `input()`.
- Files are created with Windows line endings (CRLF), the same as the ones already in the repository.
