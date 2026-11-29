#!/usr/bin/env python3
"""
Markdown Link Validator for PromptBench.
Scans all tracked markdown files in the repository to ensure:
1. No 'file://' URI links exist.
2. No absolute filesystem paths (e.g., C:/... or /...) exist in links.
3. All relative links resolve to existing files or directories.
"""

import os
import re
import sys
import subprocess

LINK_REGEX = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')

def get_tracked_markdown_files(repo_root):
    res = subprocess.run(
        ["git", "ls-files", "*.md"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True
    )
    files = [f.strip() for f in res.stdout.splitlines() if f.strip().endswith(".md")]
    return files

def validate_markdown_file(repo_root, rel_md_path):
    abs_md_path = os.path.join(repo_root, rel_md_path)
    if not os.path.isfile(abs_md_path):
        return [f"File does not exist: {rel_md_path}"]

    errors = []
    with open(abs_md_path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    md_dir = os.path.dirname(abs_md_path)

    for match in LINK_REGEX.finditer(content):
        link_text = match.group(1)
        raw_target = match.group(2).strip()

        # Split off title if present, e.g., (url "title")
        target = raw_target.split()[0] if raw_target else ""

        # Ignore empty or anchor-only links
        if not target or target.startswith("#"):
            continue

        # Ignore external web links
        if target.startswith(("http://", "https://", "mailto:")):
            continue

        # Check for file:// protocol
        if target.startswith("file://"):
            errors.append(f"[{rel_md_path}] Forbidden 'file://' link found: {target}")
            continue

        # Check for Windows absolute drive path (e.g., C:\ or C:/)
        if re.match(r'^[a-zA-Z]:[/\\]', target):
            errors.append(f"[{rel_md_path}] Forbidden absolute drive path found: {target}")
            continue

        # Check for unix-style root absolute path (e.g., /path/to)
        if target.startswith("/") or target.startswith("\\"):
            errors.append(f"[{rel_md_path}] Forbidden root-absolute path found: {target}")
            continue

        # Relative link validation
        # Separate anchor if present: path#anchor
        file_part = target.split("#")[0]
        if not file_part:
            continue

        # Normalize relative path
        resolved = os.path.normpath(os.path.join(md_dir, file_part))
        if not os.path.exists(resolved):
            errors.append(f"[{rel_md_path}] Broken relative link: '{target}' -> resolved '{resolved}' does not exist")

    return errors

def main():
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    print(f"Scanning tracked markdown files in: {repo_root}")
    tracked_files = get_tracked_markdown_files(repo_root)
    print(f"Found {len(tracked_files)} tracked markdown file(s).")

    all_errors = []
    for md_file in tracked_files:
        errs = validate_markdown_file(repo_root, md_file)
        if errs:
            all_errors.extend(errs)

    if all_errors:
        print("\nFAILED: Found markdown link violations:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print("\nSUCCESS: All tracked markdown links are valid relative links!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
