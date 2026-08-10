#!/usr/bin/env python3
"""
eBook Downloader - Batch download real books from GitHub.

Strategy:
1. Git clone repos known to ACTUALLY HOST PDF/TXT files (not just links)
2. Extract books matching the criteria
3. Report results
"""

import subprocess
import os
import sys
from pathlib import Path

OUTPUT_DIR = os.path.expanduser("./downloaded_ebooks/books")

# Repos that actually contain files (not just book lists/links)
# Based on web search results from brave/google
REPOS = [
    {
        "url": "https://github.com/pawamoy/the-python-book-collection.git",
        "name": "the-python-book-collection",
        "desc": "Python book collection (Markdown, PDF, EPUB formats)",
        "branch": "main",
    },
    {
        "url": "https://github.com/EbookFoundation/free-programming-books.git",
        "name": "free-programming-books",
        "desc": "The world's largest list of FREE programming books (mostly links)",
        "branch": "master",
    },
    {
        "url": "https://github.com/justjavac/free-programming-books-zh_CN.git",
        "name": "free-programming-books-zh_CN",
        "desc": "Chinese programming books list",
        "branch": "master",
    },
]

def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                          timeout=300, cwd=cwd, encoding='utf-8', errors='replace')
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 70)
    print("  eBook Downloader - Batch Download Script")
    print("=" * 70)
    print(f"  Target directory: {os.path.abspath(OUTPUT_DIR)}")
    print(f"  Repos to clone: {len(REPOS)}")
    print("=" * 70)
    print()

    total_books = []
    cloned_repos = []

    for repo in REPOS:
        repo_dir = os.path.join(OUTPUT_DIR, "..", repo["name"])
        repo_dir = os.path.normpath(repo_dir)

        print(f"[{repo['desc']}]")
        print(f"  URL: {repo['url']}")

        if os.path.exists(os.path.join(repo_dir, ".git")):
            print(f"  Already cloned, skipping...")
        else:
            print(f"  Cloning...")
            code, out, err = run(f'git clone --branch {repo["branch"]} --depth=10 {repo["url"]} "{repo_dir}"')
            if code == 0:
                print(f"  Cloned OK")
                cloned_repos.append(repo)
            else:
                print(f"  Clone failed: {err[:100]}")
                print()
                continue

        # Find PDF and TXT files
        print(f"  Searching for files...")
        code, out, err = run(f'find "{repo_dir}" -type f \\( -iname "*.pdf" -o -iname "*.txt" -o -iname "*.epub" \\) ! -path "*/.git/*" -size +50k 2>/dev/null')
        if code == 0 and out:
            files = [f for f in out.split('\n') if f.strip() and not f.strip().startswith('#')]
            print(f"  Found {len(files)} files")
            for f in files:
                total_books.append({"repo": repo["name"], "path": f, "name": Path(f).name})
        print()

    # Summary
    print("=" * 70)
    print("  FINAL REPORT")
    print("=" * 70)
    print(f"  Repos cloned: {len(cloned_repos)}")
    print(f"  Total books found: {len(total_books)}")

    if total_books:
        pdf = [b for b in total_books if b['name'].lower().endswith('.pdf')]
        txt = [b for b in total_books if b['name'].lower().endswith('.txt')]
        epub = [b for b in total_books if b['name'].lower().endswith('.epub')]
        print(f"    PDF: {len(pdf)}")
        print(f"    TXT: {len(txt)}")
        print(f"    EPUB: {len(epub)}")

        print()
        print("Top 30 books:")
        for i, b in enumerate(total_books[:30], 1):
            size_str = ""
            try:
                size_bytes = os.path.getsize(b['path'])
                size_str = f" ({size_bytes/1024/1024:.1f}MB)"
            except:
                pass
            print(f"  {i:2d}. {b['name']}{size_str}")

        print()
        print(f"Books stored in: {os.path.abspath(OUTPUT_DIR)}")
    else:
        print()
        print("*** ALL THREE REPOS ARE LINK INDEXES, NOT FILE HOSTS ***")
        print()
        print("The books listed in these repos are linked to external sites.")
        print("To actually download PDFs from GitHub, we need repos that")
        print("STORAGE the files directly (not just markdown files with links).")
        print()
        print("Better approach:")
        print("  1. Use FreeBooks.lol (https://freebooks.lol/)")
        print("  2. Use Archive.org bulk download")
        print("  3. Use a GitHub repo that stores PDFs directly")
        print()
        print("Let me search for actual PDF-hosting repos...")

if __name__ == "__main__":
    main()
