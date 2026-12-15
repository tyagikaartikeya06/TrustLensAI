import json
import time
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import requests

BASE = Path("backend/app/ml/datasets/claim_verification")
CACHE = BASE / "wikipedia_cache"
OUTPUT = CACHE / "articles.jsonl"
FAILED = CACHE / "failed_articles.jsonl"

DATASET = BASE / "fever_labelled_dev.parquet"
API = "https://en.wikipedia.org/w/api.php"

CACHE.mkdir(parents=True, exist_ok=True)

def decode_title(title):
    replacements = {
        "-LRB-": "(", "-RRB-": ")",
        "-LSB-": "[", "-RSB-": "]",
        "-LCB-": "{", "-RCB-": "}",
        "_": " "
    }
    for old, new in replacements.items():
        title = title.replace(old, new)
    return title

df = pd.read_parquet(DATASET)
titles = sorted(set(
    df["evidence_wiki_url"].dropna().astype(str)
) - {""})

completed = set()

if OUTPUT.exists():
    with OUTPUT.open("r", encoding="utf-8") as f:
        for line in f:
            try:
                completed.add(json.loads(line)["original_title"])
            except (json.JSONDecodeError, KeyError):
                continue

print("Total required articles:", len(titles))
print("Already cached:", len(completed))
print("Remaining:", len(titles) - len(completed))

session = requests.Session()
session.headers.update({
    "User-Agent": "TrustLensAI/1.0 (academic research project)"
})

success = 0
failure = 0

with OUTPUT.open("a", encoding="utf-8") as out, \
     FAILED.open("a", encoding="utf-8") as failed:

    for index, original in enumerate(titles, 1):
        if original in completed:
            continue

        title = decode_title(original)
        record = None
        error = None

        for attempt in range(4):
            try:
                response = session.get(
                    API,
                    params={
                        "action": "query",
                        "format": "json",
                        "prop": "extracts",
                        "explaintext": 1,
                        "redirects": 1,
                        "titles": title
                    },
                    timeout=45
                )
                if response.status_code == 429:
                    wait = response.headers.get("Retry-After")
                    wait = float(wait) if wait and wait.isdigit() else min(120, 15 * (2 ** attempt))
                    print(f"Rate limited. Waiting {wait:.0f} seconds...", flush=True)
                    time.sleep(wait)
                    error = "HTTP 429 rate limit"
                    continue

                if response.status_code in (500, 502, 503, 504):
                    wait = min(120, 10 * (2 ** attempt))
                    print(f"Server error {response.status_code}. Waiting {wait} seconds...", flush=True)
                    time.sleep(wait)
                    error = f"HTTP {response.status_code}"
                    continue

                response.raise_for_status()

                pages = response.json().get("query", {}).get("pages", {})
                page = next(iter(pages.values()), {})

                extract = page.get("extract", "")

                if page.get("pageid") and extract.strip():
                    record = {
                        "original_title": original,
                        "requested_title": title,
                        "resolved_title": page.get("title"),
                        "page_id": page.get("pageid"),
                        "extract": extract,
                        "retrieved_at": datetime.now(
                            timezone.utc
                        ).isoformat(),
                        "source": "English Wikipedia API",
                        "source_url": (
                            "https://en.wikipedia.org/?curid="
                            + str(page["pageid"])
                        )
                    }
                    break

                error = "Page unavailable or empty extract"
                break

            except Exception as exc:
                error = str(exc)
                time.sleep(2 ** attempt)

        if record:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            out.flush()
            completed.add(original)
            success += 1
        else:
            failed.write(json.dumps({
                "original_title": original,
                "requested_title": title,
                "error": error
            }, ensure_ascii=False) + "\n")
            failed.flush()
            failure += 1

        if index % 25 == 0 or index == len(titles):
            print(
                f"Progress: {index}/{len(titles)} | "
                f"Success this run: {success} | "
                f"Failed this run: {failure} | "
                f"Cached total: {len(completed)}",
                flush=True
            )

        time.sleep(2.0)

print("\nDownload run completed.")
print("Total cached:", len(completed))
print("Successful this run:", success)
print("Failed this run:", failure)
print("Cache file:", OUTPUT)
print("Failure log:", FAILED)
