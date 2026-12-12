# Test Results Generator

A lightweight desktop tool that speeds up test evidence collection. Load your test cases from Excel, capture and annotate screenshots for each one, and generate a Word report in a single click.

> **Internal tool.** This project is used by our team to cut down the manual work of documenting test execution. It is not a published package, so don't expect stars or downloads.

---

## Why this exists

After testing a Jira story, we usually have to attach proof that every test case was executed: a Word document with a screenshot under each test case. Doing that by hand means taking screenshots, marking them up, renaming files and pasting everything into Word, one test case at a time.

Test Results Generator replaces that with a guided flow.

## Features

- **Excel-driven.** Test cases are loaded from an Excel file; no manual entry.
- **Always-on-top control window.** Shows the current test case while you work in another application.
- **One-key capture.** Press `Alt+C` (or the capture button) to grab the full screen.
- **Built-in annotation.** Draw red boxes and yellow highlights before saving.
- **Multiple screenshots per test case.** Capture as many as you need; all are included in the report.
- **Automatic organisation.** Screenshots are saved per story, in a timestamped folder, named by test case ID.
- **One-click Word report.** Generates `Test_Results_<Jira ID>.docx` with each test case and its screenshots.

## How it works

1. Click **1. Load Excel File** and choose your test case file.
2. The first test case appears in the window. Use **<< Prev** / **Next >>** to move between test cases.
3. Perform the test in your application, then press **Alt+C** (or click the capture button).
4. The window hides, the screen is captured, and a full-screen annotation view opens.
5. Annotate (see controls below) and press **Enter** to save.
6. Repeat for every test case.
7. Click **2. Generate Word Report** and choose where to save the `.docx`.

### Annotation controls

| Action | Result |
|---|---|
| Left-click + drag | Draw a red box |
| Right-click + drag | Draw a yellow highlight |
| `Ctrl+Z` | Undo the last annotation |
| `Enter` | Save the screenshot |
| `Esc` | Cancel without saving |

## Excel file format

The tool needs a test case ID column and a description column. Column names are detected automatically:

| Purpose | Detected column names (case-insensitive) |
|---|---|
| Test case ID | `TC#`, `TC_ID`, `ID`, `TestCaseID` |
| Description | Any column whose name contains `description` |
| Jira ID (optional) | Any column whose name contains `story id` |

- If the ID and description columns can't be found by name, the **first two columns** are used.
- If a `Story ID` column exists, the **first non-empty value** is used as the Jira ID in the report title and file names. Otherwise `Jira_ID` is used.
- Rows with an empty ID or description are skipped.

Example:

| Story ID | TC# | Description |
|---|---|---|
| PROJ-1234 | TC01 | Verify the user can log in with valid credentials |
| | TC02 | Verify an error is shown for an invalid password |

## Installation

**Requirements**

- Python 3.10 or later
- Tkinter (included with the standard Python installers for Windows and macOS)

**Steps**

```bash
git clone https://github.com/nakka-Girish/TestResultsGenerator.git
cd TestResultsGenerator

# optional but recommended
python -m venv v
# Windows:
v\Scripts\activate
# macOS / Linux:
source v/bin/activate

pip install -r requirements.txt
```

## Usage

```bash
python app.py
```

## Output

- **Screenshots:** `temp_screenshots/TestResults-<Jira ID>_<YYYYMMDD_HHMMSS>/`, named `<TC#>_<HHMMSS>.png`
- **Report:** a Word document saved wherever you choose, with default name `Test_Results_<Jira ID>.docx`

In the report, each test case appears as its ID and description, followed by its screenshots (6 inches wide). Test cases with no screenshots keep a blank space so they are easy to spot.

## Project structure

```
TestResultsGenerator/
├── app.py                      # Entry point; launches the Tkinter window
├── test_results_generator.py   # Main UI and workflow logic
├── requirements.txt
└── utils/
    ├── excel_loader.py         # Reads test cases from Excel
    ├── screenshot_handler.py   # Screen capture, annotation, saving
    └── word_generator.py       # Builds the Word report
```

## Dependencies

| Package | Used for |
|---|---|
| `pandas`, `openpyxl` | Reading the Excel file |
| `pillow` | Screen capture and image annotation |
| `python-docx` | Generating the Word report |

## Troubleshooting

- **Failed to load Excel.** Use an `.xlsx` file. Older `.xls` files need the extra `xlrd` package, which isn't in `requirements.txt` (`pip install xlrd`).
- **Screenshot looks blurry on Windows.** The app enables DPI awareness automatically on Windows; make sure you run it with `python app.py`.
- **No screenshots in the report.** Screenshots are matched to test cases by ID. Make sure you captured them while the right test case was selected, and that the report is generated from the same session.
- **Alt+C does nothing.** Click the tool window once to give it focus. The shortcut works only while the tool window is active. The on-screen capture button always works.

## Current limitations

- Captures the **whole screen**, not a selected region.
- A person still performs every test step; the tool only documents the results.
- Screenshots are stored in `temp_screenshots/`, which is excluded from git along with `*.docx`.

## Roadmap

Planned improvements:

- **Claude + Playwright integration.** Let Claude read the test cases, execute the steps in a browser through Playwright, capture the evidence automatically, and record pass/fail results in the report.
- Region-based screen capture.
- Pass/fail status and notes per test case in the Word report.

## Contributing

This is an internal team tool. If you have an idea or find a bug, raise it with the maintainer or open an issue.

## Maintainer

[nakka-Girish](https://github.com/nakka-Girish)
