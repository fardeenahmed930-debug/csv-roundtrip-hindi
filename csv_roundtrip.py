"""Report cell changes between CSV files using stable record IDs."""
import argparse
import csv
import json
from pathlib import Path
import sys


def load_csv(path, id_column):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        columns = next(reader, [])
        if not columns or any(not col.strip() for col in columns) or len(set(columns)) != len(columns):
            raise ValueError(f"{path}: headers must be nonempty and unique")
        if id_column not in columns:
            raise ValueError(f"{path}: missing ID column {id_column!r}")
        id_index = columns.index(id_column)
        records = {}
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(f"{path}: line {reader.line_num}: expected {len(columns)} cells")
            key = row[id_index]
            if not key.strip() or key in records:
                raise ValueError(f"{path}: line {reader.line_num}: blank or duplicate ID {key!r}")
            records[key] = dict(zip(columns, row))
    return columns, records


def compare(original, exported, id_column="id"):
    old_columns, old = load_csv(original, id_column)
    new_columns, new = load_csv(exported, id_column)
    old_set, new_set = set(old_columns), set(new_columns)
    common = [column for column in old_columns if column != id_column and column in new_set]
    return {
        "removed_columns": sorted(old_set - new_set),
        "added_columns": sorted(new_set - old_set),
        "removed_ids": sorted(old.keys() - new.keys()),
        "added_ids": sorted(new.keys() - old.keys()),
        "changed_cells": [
            {"record_id": key, "column": column,
             "before": old[key][column], "after": new[key][column]}
            for key in sorted(old.keys() & new.keys())
            for column in common
            if old[key][column] != new[key][column]
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original")
    parser.add_argument("exported")
    parser.add_argument("--id-column", default="id", help="stable key column (default: id)")
    args = parser.parse_args(argv)
    try:
        report = compare(args.original, args.exported, args.id_column)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"error: {error}\n")
    # ASCII JSON escapes keep Hindi text lossless on legacy Windows consoles.
    print(json.dumps(report, indent=2))
    return int(any(report.values()))


if __name__ == "__main__":
    sys.exit(main())
