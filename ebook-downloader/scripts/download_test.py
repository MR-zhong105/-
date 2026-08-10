import os
import json
import time
import urllib.request
import urllib.parse
import ssl
import argparse
from pathlib import Path

# SSL settings
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

class RateLimiter:
    def __init__(self, max_per_second=1):
        self.max_per_second = max_per_second
        self.last_requests = []

    def wait(self):
        now = time.time()
        self.last_requests = [t for t in self.last_requests if now - t < 1.0]
        if len(self.last_requests) >= self.max_per_second:
            wait_time = 1.0 - (now - self.last_requests[0])
            if wait_time > 0:
                time.sleep(wait_time)
        self.last_requests.append(time.time())

rate_limiter = RateLimiter(max_per_second=1)

def search_github_files(query, max_results=100):
    """Search GitHub for files using code search API"""
    # GitHub code search doesn't have a public API without auth
    # Use repository search + single level contents call instead
    pass

def search_repos(query, per_page=10):
    """Search GitHub repositories"""
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=stars&order=desc&per_page={per_page}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ClaudeCode-EBook-Downloader/1.0"
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        resp = urllib.request.urlopen(req, context=ctx, timeout=15)
        return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        print(f"  [ERR] Search failed: {e}")
        return {"items": [], "total_count": 0}

def get_single_level_contents(repo_owner, repo_name, branch="master"):
    """Get top-level and 2nd-level directory contents without recursion"""
    results = []
    url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/?ref={branch}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Mozilla/5.0"
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        resp = urllib.request.urlopen(req, context=ctx, timeout=15)
        items = json.loads(resp.read().decode('utf-8'))
        for item in items:
            if item['type'] == 'file':
                ext = Path(item['name']).suffix.lower()
                if ext in ('.pdf', '.txt', '.epub'):
                    size_kb = int(item['size']) / 1024
                    if size_kb > 50:
                        results.append({
                            "path": item['path'],
                            "name": item['name'],
                            "size_kb": round(size_kb, 1),
                            "download_url": item['download_url'],
                            "ext": ext
                        })
            elif item['type'] == 'dir':
                # Check one level deeper
                dir_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{urllib.parse.quote(item['path'])}?ref={branch}"
                dir_req = urllib.request.Request(dir_url, headers=headers)
                try:
                    dir_resp = urllib.request.urlopen(dir_req, context=ctx, timeout=10)
                    dir_items = json.loads(dir_resp.read().decode('utf-8'))
                    for sub in dir_items:
                        if sub['type'] == 'file':
                            ext = Path(sub['name']).suffix.lower()
                            if ext in ('.pdf', '.txt', '.epub'):
                                size_kb = int(sub['size']) / 1024
                                if size_kb > 50:
                                    results.append({
                                        "path": sub['path'],
                                        "name": sub['name'],
                                        "size_kb": round(size_kb, 1),
                                        "download_url": sub['download_url'],
                                        "ext": ext
                                    })
                except:
                    pass
    except Exception as e:
        print(f"    [ERR] {e}")
    return results

def download_file(url, dest_path, rate_limiter):
    """Download a file with rate limiting"""
    rate_limiter.wait()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        if os.path.exists(dest_path):
            existing_size = os.path.getsize(dest_path)
            req_head = urllib.request.Request(url, headers=headers)
            resp_head = urllib.request.urlopen(req_head, context=ctx, timeout=10)
            remote_size = int(resp_head.headers.get('Content-Length', 0))
            if existing_size == remote_size and existing_size > 0:
                return "skipped"

        resp = urllib.request.urlopen(req, context=ctx, timeout=60)

        with open(dest_path, 'wb') as f:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                f.write(chunk)

        return "ok"
    except Exception as e:
        tmp_path = dest_path + ".part"
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return "failed"

def main():
    parser = argparse.ArgumentParser(description="Batch download eBooks from GitHub")
    parser.add_argument("-o", "--output", default="./downloaded_ebooks", help="Output directory")
    parser.add_argument("-n", "--max-books", type=int, default=30, help="Max books to download")
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    print("=" * 70)
    print("  eBook Downloader - GitHub Batch Download (Phase 1 Test)")
    print("=" * 70)
    print(f"  Target: {args.max_books} books")
    print(f"  Output: {os.path.abspath(args.output)}")
    print("=" * 70)
    print()

    # Strategy: Search for well-known ebook repos, list their books
    # This avoids hitting rate limits by being selective
    repos_to_check = [
        ("EbookFoundation", "free-programming-books"),
        ("justjavac", "free-programming-books-zh_CN"),
        ("SukkaW", "LoveBooks"),
    ]

    candidates = []
    seen_urls = set()

    for repo_owner, repo_name in repos_to_check:
        repo_key = f"{repo_owner}/{repo_name}"
        print(f"[+] Processing: {repo_key}")

        try:
            # Get repo info
            info_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}"
            info_req = urllib.request.Request(info_url, headers={"Accept": "application/vnd.github+json", "User-Agent": "Mozilla/5.0"})
            info_resp = urllib.request.urlopen(info_req, context=ctx, timeout=10)
            info = json.loads(info_resp.read().decode('utf-8'))
            stars = info.get('stargazers_count', 0)
            print(f"    Stars: {stars}")

            # Get contents (non-recursive, 2 levels only)
            books = get_single_level_contents(repo_owner, repo_name)
            print(f"    Found {len(books)} book files")

            for book in books:
                url = book["download_url"]
                if url not in seen_urls:
                    seen_urls.add(url)
                    book["repo"] = repo_key
                    book["stars"] = stars
                    candidates.append(book)
        except Exception as e:
            print(f"    [ERR] {e}")

    # Sort by repo stars, take top N
    candidates.sort(key=lambda x: x.get("stars", 0), reverse=True)
    candidates = candidates[:args.max_books]

    print()
    print(f"Total candidates: {len(candidates)}")
    print()

    if not candidates:
        print("WARNING: No books found in 2 levels. GitHub API has rate limits.")
        print()
        print("ALTERNATIVE APPROACH:")
        print("The download script needs either:")
        print("  1. A GitHub Personal Access Token to avoid rate limits")
        print("  2. Direct download from known ebook repositories")
        print()
        print("Known public ebook repos with direct downloads:")
        print("  - https://github.com/EbookFoundation/free-programming-books (391k stars)")
        print("  - https://github.com/justjavac/free-programming-books-zh_CN (117k stars)")
        print("  - https://github.com/SukkaW/LoveBooks (33k stars)")
        print()
        print("For batch downloading, recommend using these repos directly:")
        print("  git clone https://github.com/EbookFoundation/free-programming-books")
        print("  git clone https://github.com/justjavac/free-programming-books-zh_CN")
        print("  find . -name '*.pdf' -o -name '*.txt' | head -50")
        print()
        print("Would you like me to try git clone approach instead?")
        return

    # Download
    print("=" * 70)
    print("[Phase 2] Downloading books...")
    print("=" * 70)

    stats = {"ok": 0, "skipped": 0, "failed": 0, "total_size_mb": 0}

    for i, book in enumerate(candidates, 1):
        repo = book["repo"]
        filename = book["name"]
        safe_name = filename.replace("/", "_").replace("\\", "_")
        dest = os.path.join(args.output, safe_name)

        try:
            status = download_file(book["download_url"], dest, rate_limiter)
        except Exception as e:
            status = "failed"

        if status == "ok":
            stats["ok"] += 1
            size = os.path.getsize(dest) / (1024 * 1024)
            print(f"  [{i}/{len(candidates)}] OK {safe_name} ({size:.1f}MB)")
            stats["total_size_mb"] += size
        elif status == "skipped":
            stats["skipped"] += 1
            print(f"  [{i}/{len(candidates)}] SKIP {safe_name}")
        else:
            stats["failed"] += 1
            print(f"  [{i}/{len(candidates)}] FAIL {safe_name}")

        time.sleep(0.5)

    print()
    print("=" * 70)
    print("  Download Report")
    print("=" * 70)
    print(f"  Success: {stats['ok']} books")
    print(f"  Skipped: {stats['skipped']}")
    print(f"  Failed: {stats['failed']}")
    print(f"  Total size: {stats['total_size_mb']:.1f} MB")
    print(f"  Saved to: {os.path.abspath(args.output)}")
    print("=" * 70)

if __name__ == "__main__":
    main()
