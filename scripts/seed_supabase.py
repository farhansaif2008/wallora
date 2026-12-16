#!/usr/bin/env python3
"""Seed the 525 bundled wallpapers into Supabase (Storage + DB).

Run this on your own machine (it needs to reach supabase.co):

    SUPABASE_SERVICE_KEY=... python3 scripts/seed_supabase.py

- Uploads every file in wallpapers/<category>/ to the `wallpapers` storage bucket.
- Inserts one row per file into public.wallpapers (title, category, file_url).
- Skips rows that already exist (same title + category), so it is safe to re-run.

Get the service key from: Supabase Dashboard → Project Settings → API → service_role.
Never commit that key. The site itself only needs the publishable/anon key.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "wallpapers" / "manifest.json"
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://dxukrriqpxsjvmvuwibj.supabase.co")
KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
BUCKET = "wallpapers"


def api(method, path, body=None, ctype="application/json"):
    req = urllib.request.Request(
        SUPABASE_URL + path, data=body, method=method,
        headers={"apikey": KEY, "Authorization": f"Bearer {KEY}",
                 "Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read()


def main():
    if not KEY:
        sys.exit("Set SUPABASE_SERVICE_KEY first (see header comment).")
    manifest = json.loads(MANIFEST.read_text())

    # existing rows (avoid duplicates on re-run)
    _, raw = api("GET", "/rest/v1/wallpapers?select=title,category&limit=2000")
    existing = {(r["title"], r["category"]) for r in json.loads(raw)}

    todo = [m for m in manifest if (m["title"], m["category"]) not in existing]
    print(f"{len(manifest)} in manifest, {len(todo)} to upload.")
    rows = []
    for i, m in enumerate(todo, 1):
        fpath = ROOT / m["file"]
        data = fpath.read_bytes()
        object_path = f"{m['category'].lower()}/{fpath.name}"
        api("POST", f"/storage/v1/object/{BUCKET}/{object_path}",
            body=data, ctype="image/jpeg")
        rows.append({"title": m["title"], "category": m["category"],
                     "file_url": f"{SUPABASE_URL}/storage/v1/object/public/{BUCKET}/{object_path}"})
        if i % 25 == 0:
            print(f"  uploaded {i}/{len(todo)}")
        if len(rows) == 50:  # insert in batches of 50
            api("POST", "/rest/v1/wallpapers",
                body=json.dumps(rows).encode(),
                ctype="application/json")
            rows = []
    if rows:
        api("POST", "/rest/v1/wallpapers",
            body=json.dumps(rows).encode(), ctype="application/json")
    print("Seed complete ✓")


if __name__ == "__main__":
    main()
