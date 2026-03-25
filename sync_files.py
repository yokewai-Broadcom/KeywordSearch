import os
import shutil
from datetime import datetime

# === SETTINGS ===
folder_path = r"S:\COQ_CCOQ"
source_submission_path = r"W:"
source_validation_path = r"U:"

TARGET_YEARS = ("2025", "2026")


def is_target_file(filename: str) -> bool:
    name_lower = filename.lower()
    return name_lower.endswith(".csv") and any(year in filename for year in TARGET_YEARS)


def scan_source(source_path: str) -> dict:
    """Return {filename: (full_path, mtime)} for qualifying CSV files in source_path."""
    candidates = {}
    if not os.path.isdir(source_path):
        print(f"[WARNING] Source path not accessible: {source_path}")
        return candidates
    for filename in os.listdir(source_path):
        if is_target_file(filename):
            full_path = os.path.join(source_path, filename)
            print(f"  [FOUND]  {full_path}", flush=True)
            try:
                mtime = os.path.getmtime(full_path)
                candidates[filename] = (full_path, mtime)
            except OSError as e:
                print(f"[WARNING] Cannot stat {full_path}: {e}")
    return candidates


def fmt_time(mtime: float) -> str:
    return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")


def main():
    print("=" * 60)
    print("FILE SYNC SCRIPT")
    print(f"Destination : {folder_path}")
    print(f"Source 1    : {source_submission_path}")
    print(f"Source 2    : {source_validation_path}")
    print(f"Year filter : {TARGET_YEARS}")
    print("=" * 60)

    # --- Build candidate map (newest source wins on conflict) ---
    submission_files = scan_source(source_submission_path)
    validation_files = scan_source(source_validation_path)

    candidates: dict[str, tuple[str, float]] = {}

    for filename, (path, mtime) in submission_files.items():
        candidates[filename] = (path, mtime)

    for filename, (path, mtime) in validation_files.items():
        if filename in candidates:
            existing_mtime = candidates[filename][1]
            if mtime > existing_mtime:
                candidates[filename] = (path, mtime)
        else:
            candidates[filename] = (path, mtime)

    print(f"\nTotal qualifying source files found: {len(candidates)}\n")

    if not os.path.isdir(folder_path):
        print(f"[ERROR] Destination folder not accessible: {folder_path}")
        return

    # --- Sync loop ---
    copied = 0
    updated = 0
    skipped = 0
    errors = 0

    processed_log: list[tuple[str, str, str]] = []  # (status, filename, src_path)

    for filename, (src_path, src_mtime) in sorted(candidates.items()):
        print(f"[READING]  {src_path}", flush=True)
        dest_path = os.path.join(folder_path, filename)
        try:
            if not os.path.exists(dest_path):
                shutil.copy2(src_path, dest_path)
                print(f"[COPIED]   {filename}")
                print(f"           src : {src_path} ({fmt_time(src_mtime)})")
                copied += 1
                processed_log.append(("COPIED", filename, src_path))
            else:
                dest_mtime = os.path.getmtime(dest_path)
                if src_mtime > dest_mtime:
                    shutil.copy2(src_path, dest_path)
                    print(f"[UPDATED]  {filename}")
                    print(f"           src : {src_path} ({fmt_time(src_mtime)})")
                    print(f"           dst : {dest_path} ({fmt_time(dest_mtime)})")
                    updated += 1
                    processed_log.append(("UPDATED", filename, src_path))
                else:
                    print(f"[SKIPPED]  {filename}  (destination is up to date)")
                    skipped += 1
                    processed_log.append(("SKIPPED", filename, src_path))
        except Exception as e:
            print(f"[ERROR]    {filename}: {e}")
            errors += 1
            processed_log.append(("ERROR", filename, src_path))

    # --- Summary ---
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Copied  : {copied}")
    print(f"  Updated : {updated}")
    print(f"  Skipped : {skipped}")
    if errors:
        print(f"  Errors  : {errors}")
    print(f"  Total   : {len(candidates)}")

    print("\n" + "-" * 60)
    print("PROCESSED FILES")
    print("-" * 60)
    col_w = max((len(s) for s, _, _ in processed_log), default=0) + 2
    for status, filename, src_path in processed_log:
        label = f"[{status}]"
        print(f"  {label:<{col_w}} {filename}")
        print(f"  {'':<{col_w}} src: {src_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
