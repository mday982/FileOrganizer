# File Organizer

A Python command-line automation tool that organizes files into category folders based on their file extensions.

## Features

- Organizes files by extension
- Creates category folders automatically
- Prevents duplicate files from being overwritten
- Supports a dry-run preview mode
- Handles file-moving errors without crashing
- Includes command-line help with `--help`
- Supports recursive organization of files in subfolders
- Records file moves and failures in a JSON history log
- Supports undoing the most recent organizer run

## Usage

Run the organizer on a folder:

```powershell
python organizer.py TestFiles
```

Preview changes without moving files:

```powershell
python organizer.py TestFiles --dry-run
```

View command-line help:

```powershell
python organizer.py --help
```

Organize files in subfolders recursively:

```powershell
python organizer.py TestFiles --recursive
```

Preview recursive changes without moving files:

```powershell
python organizer.py TestFiles --recursive --dry-run
```

Undo the most recent organizer run:

```powershell
python organizer.py TestFiles --undo

## Supported Categories

- Images
- Documents
- Audio
- Videos
- Archives
- Spreadsheets
- Presentations
- Code
- Other

## How It Works

1. The program scans the folder you provide.
2. Each file is categorized based on its file extension.
3. The appropriate category folder is created if needed.
4. Files are moved into their category folders.
5. Duplicate filenames are automatically renamed to prevent overwriting.
6. Dry-run mode can preview changes without moving anything.

## Logging

Successful organizer runs are recorded in:

```text
.file_organizer_log.json

## Requirements

- Python 3
- No external Python packages required

## What I Learned

- Working with files and folders using `pathlib`
- Using dictionaries to map file extensions to categories
- Writing reusable functions
- Handling errors with `try` and `except`
- Working with command-line arguments using `argparse`
- Adding a dry-run mode for safer automation
- Using type hints and docstrings to improve code readability
- Refactoring code into a cleaner program structure

## Project Status

Complete — core functionality implemented and tested.