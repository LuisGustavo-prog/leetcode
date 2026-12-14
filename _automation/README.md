# _automation

A Python tool that creates the file for a LeetCode exercise, already in the repository's standard format. Instead of building everything by hand, you copy the problem statement and the starter code from LeetCode, and the script generates the numbered file in the right folder, with the statement as comments and the examples ready to run.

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

The script shows a summary (problem, method, number of examples and the file path) and asks for confirmation. Press Enter to create the file or `n` to cancel. Once created, the file opens in VS Code.

At these prompts the tool only waits for a single key (Enter, or `n` on the confirmation). Anything typed or pasted in the terminal is ignored, so there is no need to paste anything: the text is always read from the clipboard.

## What it generates

The file goes into the topic folder inside `exercises/`, and both the folder and the file get a two-digit number, following the order of the `README.md` in the repository root. The `exercises/` folder is created automatically if it does not exist.

```
exercises/
└── 02. Two Pointers/
    └── 01. Valid Palindrome.py
```

The folder name is the `EXERCISES_DIR` constant at the top of `main.py`.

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
```

The statement becomes a comment at the top, the `Solution` class comes with `pass`, and each example becomes a `print` with named arguments and the expected result in `# Output:`.

## How the script finds the folder and the number

The tool reads the `README.md` in the repository root (it is never modified). The expected format is:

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
├── main.py              entry point and main flow
├── core/                logic, does not touch the computer
│   ├── errors.py          the tool's standard error (AutomationError)
│   ├── readme_reader.py   reads the README and finds the folder and position
│   ├── problem_parser.py  extracts title, statement and examples from the copied text
│   ├── code_parser.py     reads the Solution class and its methods
│   └── file_builder.py    builds the final file content
├── system/              parts that interact with the computer
│   ├── clipboard.py       reads the clipboard (tkinter)
│   ├── keyboard.py        waits for Enter or Y/N and ignores typed or pasted text
│   └── writer.py          validates names, creates folder and file, opens VS Code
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
- The Enter-only input works in Windows terminals. On other systems it falls back to the regular `input()`.
- Files are created with Windows line endings (CRLF), the same as the ones already in the repository.
