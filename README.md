# Wallora — Free HD Wallpapers

A wallpaper gallery with **525 wallpapers — 105 in each category**
(Cars, Nature, Gaming, Space, Other), plus admin bulk upload.

## Run locally

```bash
npm install
npm start          # http://localhost:3000
```

Or just open `index.html` — the gallery works standalone (it falls back to
the bundled library in `wallpapers/manifest.json` when Supabase is
unreachable).

## How it works

- **Gallery** (`index.html`) reads from Supabase (`public.wallpapers` table)
  when available, otherwise from `wallpapers/manifest.json`.
- **Pagination** — 24 wallpapers per page with “Load more”, so the 500+
  library stays fast. Category buttons show live counts.
- **Admin bulk upload** — log in as admin, select *multiple* images at once;
  they upload one-by-one with a progress bar into the chosen category.
- **Local API** (`server.js`) — `POST /api/upload` (single) and
  `POST /api/upload-multiple` (up to 100 files), `GET /api/stats`.

## The 525 wallpapers

Original, copyright-free HD art (1600×900) generated procedurally:

```bash
python3 scripts/generate_wallpapers.py --count 105   # regenerate anytime
```

Files live in `wallpapers/<category>/<category>-NNN.jpg` with
`wallpapers/manifest.json` as the index.

## Seed Supabase (optional)

The bundled files are served straight from the repo, so seeding is only
needed if you want copies in Supabase Storage:

```bash
# 1) DB rows only (fast) — run scripts/seed.sql in the Supabase SQL editor, or
# 2) Storage + DB rows (run on your machine, needs the service_role key):
SUPABASE_SERVICE_KEY=... python3 scripts/seed_supabase.py
```

Both are idempotent — safe to re-run.

## Supabase setup

- Project: `dxukrriqpxsjvmvuwibj` (`supabase-auth-Wallora`)
- Table `public.wallpapers (id, title, category, file_url, created_at)`
- Storage bucket `wallpapers` (public read, admin-only write)
- Table `public.admins (user_id)` — only listed admins can upload/delete
