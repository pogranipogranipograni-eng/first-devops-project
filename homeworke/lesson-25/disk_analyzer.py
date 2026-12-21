#!/usr/bin/env python3
"""Build a JSON disk usage report for a directory tree."""

import json
import os
import sys


def analyze(root: str) -> dict:
    total_bytes = 0
    file_count = 0
    largest = []
    by_extension = {}
    skipped = []

    def on_walk_error(error: OSError) -> None:
        path = error.filename if error.filename else root
        skipped.append(path)

    for dirpath, _dirnames, filenames in os.walk(root, onerror=on_walk_error):
        for name in filenames:
            path = os.path.join(dirpath, name)
            try:
                size = os.path.getsize(path)
            except OSError:
                skipped.append(path)
                continue

            total_bytes += size
            file_count += 1
            largest.append((size, path))

            ext = os.path.splitext(name)[1].lower()
            if ext not in by_extension:
                by_extension[ext] = {"count": 0, "bytes": 0}
            by_extension[ext]["count"] += 1
            by_extension[ext]["bytes"] += size

    largest.sort(reverse=True)
    top_ten = [{"path": path, "size": size} for size, path in largest[:10]]

    return {
        "root": os.path.abspath(root),
        "total_bytes": total_bytes,
        "file_count": file_count,
        "largest_files": top_ten,
        "by_extension": by_extension,
        "skipped": skipped,
    }


def save_atomic(report: dict, output_path: str) -> None:
    tmp_path = output_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    os.replace(tmp_path, output_path)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: disk_analyzer.py DIRECTORY", file=sys.stderr)
        sys.exit(1)

    report = analyze(sys.argv[1])
    save_atomic(report, "disk_report.json")


if __name__ == "__main__":
    main()