#!/usr/bin/env python3
"""
Pre-commit hook to detect and auto-fix quoted values in env files.

Detects patterns like:
    VAR="value"  -> VAR=value
    VAR='value'  -> VAR=value

But preserves internal quotes like:
    VAR=value"with"quotes
    JSON={"key":"value"}
"""

import re
import sys
from pathlib import Path


# Pattern matches: VAR_NAME="value" or VAR_NAME='value'
# Where quotes are at the very start and end of the value only
# Group 1: variable name
# Group 2: quote character (single or double)
# Group 3: value content (between quotes) - can be empty
QUOTED_VALUE_PATTERN = re.compile(
    r'^([A-Za-z_][A-Za-z0-9_]*)=(["\'])(.*)\2$',
    re.MULTILINE
)


def check_and_fix_file(file_path: Path) -> tuple[bool, list[str]]:
    """
    Check a file for quoted env values and auto-fix them.
    
    Args:
        file_path: Path to the file to check
        
    Returns:
        Tuple of (was_modified, list of change descriptions)
    """
    try:
        content = file_path.read_text()
    except UnicodeDecodeError:
        return False, [f"Error: Could not read {file_path} (not a text file)"]
    except Exception as e:
        return False, [f"Error reading {file_path}: {e}"]

    original_content = content
    changes: list[str] = []
    line_number = 0

    def replace_quoted_value(match: re.Match) -> str:
        nonlocal line_number, changes
        line_number += 1
        var_name = match.group(1)
        quote_char = match.group(2)
        value = match.group(3)
        
        # Record the change
        old_line = f'{var_name}={quote_char}{value}{quote_char}'
        new_line = f'{var_name}={value}'
        changes.append(
            f"Line {line_number}: Removed {quote_char} quotes from {var_name}\n"
            f"  Before: {old_line}\n"
            f"  After:  {new_line}"
        )
        
        return new_line

    # Process line by line to get accurate line numbers
    lines = content.split('\n')
    new_lines = []
    
    for i, line in enumerate(lines, start=1):
        # Check if this line matches our pattern
        match = QUOTED_VALUE_PATTERN.match(line)
        if match:
            var_name = match.group(1)
            quote_char = match.group(2)
            value = match.group(3)
            new_line = f'{var_name}={value}'
            changes.append(
                f"Line {i}: Removed {quote_char} quotes from {var_name}\n"
                f"  Before: {line}\n"
                f"  After:  {new_line}"
            )
            new_lines.append(new_line)
        else:
            new_lines.append(line)
    
    new_content = '\n'.join(new_lines)

    if new_content != original_content:
        file_path.write_text(new_content)
        return True, changes
    
    return False, []


def main() -> int:
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: check_env.py <file1> [file2] ...")
        print("Check env files for quoted values and auto-fix them.")
        return 1

    files = [Path(f) for f in sys.argv[1:]]
    total_changes = 0
    all_changes: list[str] = []

    for file_path in files:
        if not file_path.exists():
            print(f"Error: File not found: {file_path}", file=sys.stderr)
            total_changes += 1
            continue
        
        was_modified, changes = check_and_fix_file(file_path)
        
        if changes:
            print(f"\n{file_path}:")
            for change in changes:
                print(f"  {change}")
            total_changes += 1
            all_changes.extend(changes)

    if all_changes:
        print(f"\n{'='*60}")
        print(f"Fixed {len(all_changes)} quoted value(s) in {total_changes} file(s)")
        print("Please review the changes and re-stage files before committing.")
        return 1  # Non-zero exit to indicate changes were made
    
    print("No quoted values found. All env files are clean!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
