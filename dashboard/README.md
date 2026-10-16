# Role Radar

A static Next.js dashboard that displays the job postings collected by the Python scraper in the parent repo (`../main.py`).

It reads `public/jobs.json` at build time — nothing is fetched client-side, there's no API route, and no database. That file is refreshed daily by a scheduled GitHub Action (`../.github/workflows/update-dashboard.yml`) that runs the scraper and commits the new snapshot if it changed; pushing to `main` is what triggers a redeploy here on Vercel.

## Local development

```bash
npm install
npm run dev
```

To preview against a fresh snapshot instead of whatever is currently committed, regenerate it from the parent directory first:

```bash
cd .. && python main.py --dashboard-out dashboard/public/jobs.json
```

## Scripts

- `npm run dev` — local dev server
- `npm run lint` — ESLint
- `npm run build` — production build (also run in CI)
