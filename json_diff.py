#!/usr/bin/env python3
"""
json-diff — Compare two JSON files and show structured differences.

Usage:
  python json_diff.py file_a.json file_b.json
  python json_diff.py file_a.json file_b.json --json    # machine-readable output
  python json_diff.py file_a.json file_b.json --no-color
  python json_diff.py file_a.json file_b.json --show-all # include unchanged keys

Zero external dependencies.
"""

import argparse
import json
import sys
from pathlib import Path


class DiffStyles:
    """ANSI color codes for terminal output."""
    GREEN = "\033[32m"
    RED = "\033[31m"
    YELLOW = "\033[33m"
    CYAN = "\033[36m"
    BOLD = "\033[1m"
    RESET = "\033[0m"

    @classmethod
    def added(cls, text):
        return f"{cls.GREEN}{text}{cls.RESET}"

    @classmethod
    def removed(cls, text):
        return f"{cls.RED}{text}{cls.RESET}"

    @classmethod
    def changed(cls, text):
        return f"{cls.YELLOW}{text}{cls.RESET}"

    @classmethod
    def key(cls, text):
        return f"{cls.CYAN}{cls.BOLD}{text}{cls.RESET}"


class NoColorStyles:
    @staticmethod
    def added(text):
        return f"[+ADDED] {text}"

    @staticmethod
    def removed(text):
        return f"[-REMOVED] {text}"

    @staticmethod
    def changed(text):
        return f"[~CHANGED] {text}"

    @staticmethod
    def key(text):
        return text


def compare_json(a, b, path="", diff=None):
    """Recursively compare two JSON values, collecting differences."""
    if diff is None:
        diff = {"added": {}, "removed": {}, "changed": {}, "unchanged": {}}

    if type(a) != type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        # Type mismatch — treat as changed
        diff["changed"][path or "(root)"] = {"from": a, "to": b, "reason": "type_mismatch"}
        return diff

    if isinstance(a, dict) and isinstance(b, dict):
        all_keys = set(a.keys()) | set(b.keys())
        for k in sorted(all_keys):
            child_path = f"{path}.{k}" if path else k
            if k not in a:
                diff["added"][child_path] = b[k]
            elif k not in b:
                diff["removed"][child_path] = a[k]
            else:
                compare_json(a[k], b[k], child_path, diff)
    elif isinstance(a, list) and isinstance(b, list):
        max_len = max(len(a), len(b))
        for i in range(max_len):
            child_path = f"{path}[{i}]"
            if i >= len(a):
                diff["added"][child_path] = b[i]
            elif i >= len(b):
                diff["removed"][child_path] = a[i]
            else:
                compare_json(a[i], b[i], child_path, diff)
    else:
        # Scalar or mismatched types
        try:
            if isinstance(a, float) and isinstance(b, float):
                equal = abs(a - b) < 1e-10
            else:
                equal = a == b
        except Exception:
            equal = False

        if equal:
            diff["unchanged"][path or "(root)"] = a
        else:
            diff["changed"][path or "(root)"] = {"from": a, "to": b, "reason": "value_changed"}

    return diff


def count_diff(diff):
    """Count total differences."""
    return len(diff["added"]) + len(diff["removed"]) + len(diff["changed"])


def format_value(val, indent=0):
    """Format a JSON value for display, truncating long strings/arrays."""
    pad = "  " * indent
    if isinstance(val, str):
        if len(val) > 100:
            return f'"{val[:100]}...({len(val)} chars total)"'
        return json.dumps(val, ensure_ascii=False)
    elif isinstance(val, (dict, list)):
        text = json.dumps(val, ensure_ascii=False, indent=2)
        if len(text) > 200:
            return json.dumps(val, ensure_ascii=False)[:200] + "..."
        return text
    else:
        return json.dumps(val, ensure_ascii=False)


def print_text_report(diff, styles, show_all=False):
    """Print a human-readable diff report."""
    total = count_diff(diff)
    if total == 0:
        print(f"{styles.added('✓ No differences found — files are identical.')}")
        return

    print(f"\n{'='*60}")
    print(f"  JSON Diff Report: {total} difference(s) found")
    print(f"{'='*60}")

    if diff["added"]:
        print(f"\n{styles.added('▼ Added keys')} ({len(diff['added'])})")
        print("-" * 40)
        for k, v in sorted(diff["added"].items()):
            print(f"  {styles.key(k)} : {format_value(v)}")

    if diff["removed"]:
        print(f"\n{styles.removed('▲ Removed keys')} ({len(diff['removed'])})")
        print("-" * 40)
        for k, v in sorted(diff["removed"].items()):
            print(f"  {styles.key(k)} : {format_value(v)}")

    if diff["changed"]:
        print(f"\n{styles.changed('● Changed values')} ({len(diff['changed'])})")
        print("-" * 40)
        for k, v in sorted(diff["changed"].items()):
            print(f"  {styles.key(k)}")
            print(f"    from: {format_value(v['from'], 2)}")
            print(f"    to:   {format_value(v['to'], 2)}")

    if show_all and diff["unchanged"]:
        print(f"\n  Unchanged keys ({len(diff['unchanged'])})")
        print("-" * 40)
        for k in sorted(diff["unchanged"]):
            print(f"    {k}")


def main():
    parser = argparse.ArgumentParser(
        description="json-diff — Compare two JSON files and show structured differences.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python json_diff.py old.json new.json
  python json_diff.py old.json new.json --json
  python json_diff.py a.json b.json --show-all
        """
    )
    parser.add_argument("file_a", help="First JSON file (the 'old' version)")
    parser.add_argument("file_b", help="Second JSON file (the 'new' version)")
    parser.add_argument("--json", action="store_true", help="Output as JSON for machine parsing")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI color output")
    parser.add_argument("--show-all", action="store_true", help="Include unchanged keys in report")

    args = parser.parse_args()

    try:
        with open(args.file_a, "r", encoding="utf-8") as f:
            data_a = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error reading {args.file_a}: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        with open(args.file_b, "r", encoding="utf-8") as f:
            data_b = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error reading {args.file_b}: {e}", file=sys.stderr)
        sys.exit(1)

    diff = compare_json(data_a, data_b)

    if args.json:
        print(json.dumps(diff, ensure_ascii=False, indent=2, default=str))
    else:
        styles = NoColorStyles() if args.no_color else DiffStyles()
        print_text_report(diff, styles, show_all=args.show_all)
        sys.exit(1 if count_diff(diff) > 0 else 0)


if __name__ == "__main__":
    main()
