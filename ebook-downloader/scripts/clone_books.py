import os
import subprocess
import sys
import json
from pathlib import Path

OUTPUT_DIR = "./downloaded_ebooks"

def run_cmd(cmd, cwd=None):
    """Run shell command and return output"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                timeout=300, cwd=cwd, encoding='utf-8', errors='replace')
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return False, "", str(e)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("=" * 70)
    print("  eBook Downloader - GitHub Clone Method")
    print("=" * 70)
    print(f"  Target: {OUTPUT_DIR}")
    print("=" * 70)
    print()

    # Clone top ebook repos (non-bare, sparse checkout only PDF/TXT)
    repos = [
        ("EbookFoundation/free-programming-books", "English Programming Books (391k stars)"),
        ("justjavac/free-programming-books-zh_CN", "Chinese Programming Books (117k stars)"),
        ("vhf/free-programming-books", "Global Free Programming Books (70k stars)"),
    ]

    books_found = []

    for repo_url, desc in repos:
        owner, name = repo_url.split("/")
        clone_dir = os.path.join(OUTPUT_DIR, name)

        if not os.path.exists(clone_dir):
            print(f"Cloning: {desc}")
            print(f"  URL: https://github.com/{repo_url}")
            success, out, err = run_cmd(f'git clone --depth=1 https://github.com/{repo_url}.git "{clone_dir}"')
            if success:
                print(f"  OK")
            else:
                print(f"  Failed: {err[:100]}")
                continue
        else:
            print(f"Already cloned: {desc}")

        # Find all PDF and TXT files
        print(f"  Searching for books...")
        success, out, err = run_cmd(f'find "{clone_dir}" -type f \\( -iname "*.pdf" -o -iname "*.txt" \\) ! -path "*/.git/*" -size +50k')
        if success and out:
            for line in out.split('\n'):
                line = line.strip()
                if line and not line.startswith('#') and Path(line).suffix.lower() in ('.pdf', '.txt'):
                    books_found.append(line)
                    print(f"    + {Path(line).name} ({line.count(os.sep)} dirs deep)")
        print()

    # Final report
    print("=" * 70)
    print("  RESULTS")
    print("=" * 70)
    print(f"  Total books found: {len(books_found)}")
    print(f"  Location: {os.path.abspath(OUTPUT_DIR)}")
    print()

    if books_found:
        # Count by type
        pdf_count = sum(1 for b in books_found if b.endswith('.pdf'))
        txt_count = sum(1 for b in books_found if b.endswith('.txt'))
        epub_count = sum(1 for b in books_found if b.endswith('.epub'))
        print(f"  PDF files: {pdf_count}")
        print(f"  TXT files: {txt_count}")
        print(f"  EPUB files: {epub_count}")

        print()
        print("Top 30 books by repo:")
        top_books = books_found[:30]
        for i, book in enumerate(top_books, 1):
            print(f"  {i:2d}. {Path(book).name}")
    else:
        print("  No books found in repositories.")
        print("  Possible reasons:")
        print("  - These repos contain book LISTINGS/REFERENCES, not the actual books")
        print("  - The books are linked externally (not stored in the repos)")
        print("  - Clone was too shallow (--depth=1)")

    print()
    print("=" * 70)

    # The key insight: free-programming-books repos DON'T contain actual books!
    # They contain BOOK LISTS and LINKS. We need a different strategy.
    if len(books_found) < 5:
        print()
        print("*** KEY INSIGHT ***")
        print("The repos we searched (free-programming-books, etc.) DON'T host")
        print("actual PDF/TXT files. They are INDEXES/LINKS to books hosted elsewhere.")
        print()
        print("To actually download books from GitHub, we need repos that STORE")
        print("the files directly, like:")
        print("  - repository-style book dumps")
        print("  - PDF collection repos")
        print("  - Archive.org bulk downloads")
        print()
        print("Want me to try a different search strategy?")

if __name__ == "__main__":
    main()
