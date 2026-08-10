import os
import json
import time
import urllib.request
import urllib.parse
import hashlib
import ssl
import subprocess
import argparse
from pathlib import Path

# SSL settings
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Rate limiter
class RateLimiter:
    def __init__(self, max_per_second=2):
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

rate_limiter = RateLimiter(max_per_second=2)

def github_search(query, per_page=30, page=1):
    """Search GitHub repositories"""
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=stars&order=desc&per_page={per_page}&page={page}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ClaudeCode-EBook-Downloader/1.0"
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        resp = urllib.request.urlopen(req, context=ctx, timeout=30)
        return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        print(f"  [ERROR] Search failed: {e}")
        return {"items": [], "total_count": 0}

def get_repo_contents(repo_owner, repo_name, path="", max_depth=3):
    """Recursively get directory contents of a GitHub repo"""
    results = []
    base_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Mozilla/5.0"
    }
    req = urllib.request.Request(base_url, headers=headers)
    try:
        resp = urllib.request.urlopen(req, context=ctx, timeout=30)
        items = json.loads(resp.read().decode('utf-8'))
        for item in items:
            if item['type'] == 'file':
                ext = Path(item['name']).suffix.lower()
                if ext in ('.pdf', '.txt', '.epub'):
                    size_kb = int(item['size']) / 1024
                    if size_kb > 50:  # only files > 50KB
                        results.append({
                            "path": item['path'],
                            "name": item['name'],
                            "size_kb": round(size_kb, 1),
                            "download_url": item['download_url'],
                            "ext": ext
                        })
            elif item['type'] == 'dir' and max_depth > 0:
                results.extend(get_repo_contents(repo_owner, repo_name, item['path'], max_depth - 1))
    except Exception as e:
        print(f"  [ERROR] Contents failed for {path}: {e}")
    return results

def download_file(url, dest_path, rate_limiter):
    """Download a file with rate limiting"""
    rate_limiter.wait()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        # Check if partially downloaded
        if os.path.exists(dest_path):
            existing_size = os.path.getsize(dest_path)
            # Check remote file size
            req_head = urllib.request.Request(url, headers=headers)
            resp_head = urllib.request.urlopen(req_head, context=ctx, timeout=15)
            remote_size = int(resp_head.headers.get('Content-Length', 0))
            if existing_size == remote_size and existing_size > 0:
                return "skipped", None  # Already complete

        # Download
        resp = urllib.request.urlopen(req, context=ctx, timeout=60)

        # Get content length for progress
        total = int(resp.headers.get('Content-Length', 0))
        downloaded = 0

        # Write to temp file first, then rename
        tmp_path = dest_path + ".part"
        with open(tmp_path, 'wb') as f:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = downloaded / total * 100
                    size_str = f"{downloaded/(1024*1024):.1f}MB"
                    if total > 1024*1024*1024:
                        total_str = f"{total/(1024*1024*1024):.1f}GB"
                    else:
                        total_str = f"{total/(1024*1024):.1f}MB"
                else:
                    size_str = f"{downloaded/1024/1024:.1f}MB"
                    total_str = "?"

        os.rename(tmp_path, dest_path)

        return "ok", f"{os.path.getsize(dest_path)/(1024*1024):.1f}MB"
    except Exception as e:
        # Clean up partial file
        tmp_path = dest_path + ".part"
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return "failed", str(e)[:60]

def search_and_download(search_terms, output_dir, max_books=30, rate_limit=2):
    """Main search and download function"""
    global rate_limiter
    rate_limiter = RateLimiter(max_per_second=rate_limit)

    # Ensure output directory
    os.makedirs(output_dir, exist_ok=True)

    print("=" * 70)
    print(f"  eBook Downloader - GitHub Batch Download")
    print("=" * 70)
    print(f"  Search terms: {search_terms}")
    print(f"  Target: {max_books} books")
    print(f"  Output: {output_dir}")
    print(f"  Rate limit: {rate_limit} req/sec")
    print("=" * 70)
    print("")

    candidates = []
    seen_urls = set()

    # Step 1: Search GitHub repositories
    print("[Phase 1] Searching GitHub repositories...")

    for term in search_terms:
        print(f"\n  Searching: \"{term}\"")
        for page in range(1, 4):  # Search up to 3 pages per term
            data = github_search(term, per_page=20, page=page)
            items = data.get("items", [])
            if not items:
                break

            found_new = 0
            for repo in items:
                repo_name = repo["full_name"]
                stars = repo.get("stargazers_count", 0)
                updated = repo.get("updated_at", "")

                # Filter: stars > 50, updated in last 2 years, has books-related name
                if stars <= 50:
                    continue
                if "ebook" not in repo_name.lower() and "book" not in repo_name.lower() and "library" not in repo_name.lower():
                    continue

                # Get repository contents
                print(f"    Checking: {repo_name} (Stars:{stars})")

                contents = get_repo_contents(*repo_name.split("/"))

                for book in contents:
                    url = book["download_url"]
                    if url not in seen_urls:
                        seen_urls.add(url)
                        book["repo"] = repo_name
                        book["stars"] = stars
                        candidates.append(book)
                        found_new += 1

            if found_new == 0:
                break

            if page >= 2 and found_new == 0:
                break

            print(f"    Found {found_new} candidate files this page")

        if len(candidates) >= max_books:
            break

    # Step 2: Sort and limit
    candidates.sort(key=lambda x: x.get("stars", 0), reverse=True)
    candidates = candidates[:max_books]

    print("")
    print("=" * 70)
    print(f"  Found {len(candidates)} candidate files")
    print("=" * 70)

    # Step 3: Download
    if not candidates:
        print("No files found to download. Try different search terms.")
        return

    print("[Phase 2] Downloading books...")
    print("-" * 70)

    stats = {"ok": 0, "skipped": 0, "failed": 0, "total_size_mb": 0}

    for i, book in enumerate(candidates, 1):
        repo = book["repo"]
        filename = book["name"]
        path = book["path"]

        # Safe filename
        safe_name = filename.replace("/", "_").replace("\\", "_")
        dest = os.path.join(output_dir, safe_name)

        try:
            status, detail = download_file(book["download_url"], dest, rate_limiter)
        except Exception as e:
            status, detail = "failed", str(e)[:60]

        if status == "ok":
            stats["ok"] += 1
            print(f"  [{i}/{len(candidates)}] OK {safe_name} ({detail})")
            stats["total_size_mb"] += os.path.getsize(dest) / (1024 * 1024)
        elif status == "skipped":
            stats["skipped"] += 1
            print(f"  [{i}/{len(candidates)}] SKIP {safe_name} (already exists)")
        else:
            stats["failed"] += 1
            print(f"  [{i}/{len(candidates)}] FAIL {safe_name} - {detail}")

        # Small delay between downloads
        if i < len(candidates):
            time.sleep(0.3)

    # Step 4: Report
    print("")
    print("=" * 70)
    print("  Download Report")
    print("=" * 70)
    print(f"  Success: {stats['ok']} books")
    print(f"  Skipped: {stats['skipped']} (already existed)")
    print(f"  Failed: {stats['failed']}")
    print(f"  Total size: {stats['total_size_mb']:.1f} MB")
    print(f"  Saved to: {os.path.abspath(output_dir)}")
    print("=" * 70)

    return stats

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch download eBooks from GitHub")
    parser.add_argument("search_terms", nargs="+", help="Search terms (e.g., 'programming books' OR 'computer science')")
    parser.add_argument("-o", "--output", default="./ebooks", help="Output directory (default: ./ebooks)")
    parser.add_argument("-n", "--max-books", type=int, default=30, help="Maximum books to download (default: 30)")
    parser.add_argument("-r", "--rate-limit", type=int, default=2, help="Rate limit requests per second (default: 2)")
    args = parser.parse_args()

    # Parse search terms - split by OR
    terms = []
    for term in args.search_terms:
        terms.extend([t.strip() for t in term.upper().split("OR") if t.strip()])
    if not terms:
        terms = args.search_terms

    search_and_download(terms, args.output, args.max_books, args.rate_limit)
