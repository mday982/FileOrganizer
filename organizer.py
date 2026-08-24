from pathlib import Path
import sys
import argparse
import json
from datetime import datetime

LOG_FILE_NAME = ".file_organizer_log.json"

FILE_CATEGORIES = {
        ".xlsx": "Spreadsheets",
    ".xls": "Spreadsheets",
    ".csv": "Spreadsheets",

    ".pptx": "Presentations",
    ".ppt": "Presentations",

    ".py": "Code",
    ".js": "Code",
    ".html": "Code",
    ".css": "Code",
    ".json": "Code",
    
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",

    ".txt": "Documents",
    ".pdf": "Documents",
    ".docx": "Documents",

    ".mp3": "Audio",
    ".wav": "Audio",

    ".mp4": "Videos",
    ".mov": "Videos",
    ".avi": "Videos",
    ".mkv": "Videos",

    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
}
def get_unique_destination(file: Path, destination: Path) -> Path:
    """Return a destination path that will not overwrite an existing file."""

    destination_file = destination / file.name
    counter = 1

    while destination_file.exists():
        destination_file = destination / f"{file.stem}_{counter}{file.suffix}"
        counter += 1

    return destination_file

def get_category(file: Path) -> str:
    """Return the category name for a file based on its extension."""

    extension = file.suffix.lower()
    return FILE_CATEGORIES.get(extension, "Other")

def load_log(folder: Path) -> dict:
    """Load existing organizer log data or return an empty log."""

    log_path = folder / LOG_FILE_NAME

    if not log_path.exists():
        return {"runs": []}

    try:
        with log_path.open("r", encoding="utf-8") as log_file:
            return json.load(log_file)
    except (json.JSONDecodeError, OSError):
        return {"runs": []}

def save_log(folder: Path, log_data: dict) -> None:
    """Save organizer log data to disk."""

    log_path = folder / LOG_FILE_NAME

    with log_path.open("w", encoding="utf-8") as log_file:
        json.dump(log_data, log_file, indent=2)

def undo_last_run(folder: Path) -> int:
    """Undo successful file moves from the most recent organizer run."""

    log_data = load_log(folder)
    runs = log_data.get("runs", [])

    if not runs:
        print("Nothing to undo.")
        return 0

    last_run = runs[-1]
    moves = last_run.get("moves", [])

    if not moves:
        print("The most recent run has no successful moves to undo.")
        return 0

    undone = 0
    remaining_moves = []

    for move in reversed(moves):
        source = Path(move["source"])
        destination = Path(move["destination"])

        if not destination.exists():
            print(f"Could not undo {destination.name}: moved file no longer exists.")
            remaining_moves.append(move)
            continue

        if source.exists():
            print(f"Could not undo {destination.name}: original location already contains a file.")
            remaining_moves.append(move)
            continue

        source.parent.mkdir(parents=True, exist_ok=True)

        try:
            destination.rename(source)
            print(f"Restored {destination.name} -> {source}")
            undone += 1
        except OSError as error:
            print(f"Could not undo {destination.name}: {error}")
            remaining_moves.append(move)

    if remaining_moves:
        last_run["moves"] = list(reversed(remaining_moves))
    else:
        runs.pop()

    save_log(folder, log_data)

    print(f"\nUndo complete! {undone} file(s) restored.")
    return undone

def organize_file(
    file: Path,
    folder: Path,
    dry_run: bool = False,
    current_run: dict | None = None
) -> int:
    """Organize a single file into the appropriate category folder."""

    category = get_category(file)

    destination = folder / category
    destination_file = get_unique_destination(file, destination)

    if dry_run:
        if file.name != destination_file.name:
            print(f"[DRY RUN] {file.name} -> {destination_file.name} -> {category}")
        else:
            print(f"[DRY RUN] {file.name} -> {category}")

        return 1

    destination.mkdir(exist_ok=True)

    try:
        file.rename(destination_file)
        if current_run is not None:
            current_run["moves"].append(
                {
                    "source": str(file.resolve()),
                    "destination": str(destination_file.resolve())
                }
            )
    except OSError as error:
        if current_run is not None:
            current_run["failures"].append(
                {
                    "source": str(file.resolve()),
                    "error": str(error)
                }
            )
        print(f"Could not move {file.name}: {error}")
        return 0

    if file.name != destination_file.name:
        print(f"{file.name} -> {destination_file.name} -> {category}")
    else:
        print(f"{file.name} -> {category}")

    return 1

def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments for the file organizer."""
    parser = argparse.ArgumentParser(
        description="Automatically organize files into category folders."
    )

    parser.add_argument(
        "folder",
        nargs="?",
        help="Folder to organize"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without moving files"
    )

    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Organize files in subfolders recursively"

    )

    parser.add_argument(
        "--undo",
        action="store_true",
        help="Undo the most recent organizer run"

)
    

    return parser.parse_args()

def main() -> None:
    """Run the file organizer command-line program."""
    args = parse_arguments()

    if args.folder:
        folder = Path(args.folder)
    else:
        folder = Path(input("Enter the folder you want to organize: ").strip().strip('"'))

    dry_run = args.dry_run
    recursive = args.recursive
    undo = args.undo

    if not folder.exists() or not folder.is_dir():
        print("Error: Please provide a valid folder.")
        sys.exit()

    if undo:
        undo_last_run(folder)
        return

    print("File Organizer started!")
    print("Looking inside:", folder)

    files_moved = 0
    files_failed = 0

    log_data = load_log(folder)

    current_run = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "dry_run": dry_run,
        "recursive": recursive,
        "moves": [],
        "failures": []
}

    if recursive:
        files = folder.rglob("*")
    else:
        files = folder.iterdir()

    for file in files:
        if not file.is_file():
            continue
        if file.name == LOG_FILE_NAME:
            continue

        category_folders = set(FILE_CATEGORIES.values()) | {"Other"}

        if recursive:
            relative_parts = file.relative_to(folder).parts

            if relative_parts[0] in category_folders:
                continue

        result = organize_file(file, folder, dry_run, current_run)
        files_moved += result
        files_failed += 1 - result

    if not dry_run and (current_run["moves"] or current_run["failures"]):
        log_data["runs"].append(current_run)
        save_log(folder, log_data)

    if dry_run:
        print(f"\nPreview only! {files_moved} file(s) would be organized.")
    else:
        print(f"\nDone! {files_moved} file(s) organized.")

        if files_failed > 0:
            print(f"Failed to organize {files_failed} file(s).")
if __name__ == "__main__":
    main()