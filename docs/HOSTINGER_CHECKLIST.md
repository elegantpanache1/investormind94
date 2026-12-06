# Hostinger compatibility checklist — Packages 1, 3 and 2 (website)

Covers website PRs #6 (Package 1: clean URLs, article pages, sitemaps), #7 (Package 3: performance and
accessibility) and #8 (Package 2: intelligence pages). Nothing here is deployed until the owner approves each step.
Hostinger deploys this repository from `main`, so **merging a PR into `main` is the production deployment.**

## 1. Before merging anything

| # | Check | How | Expected |
|---|---|---|---|
| 1 | PHP version | hPanel → Advanced → PHP Configuration | PHP 8.x (minimum 7.4). The pages use `mb_*` functions and array destructuring. |
| 2 | PHP extensions | same page → PHP extensions | `mbstring`, `json`, and `curl` (or `allow_url_fopen` on) are enabled |
| 3 | `.htaccess` honoured | Hostinger runs LiteSpeed, which reads Apache `.htaccess` | `mod_rewrite` rules work (Hostinger default). No `<If>` blocks or regex look-arounds are used. |
| 4 | Outbound HTTPS from PHP | article pages and sitemaps read `https://investormind94-bot-production.up.railway.app/api/feed.json` | Allowed by default on Hostinger shared hosting. If blocked, article pages answer 503 (not 404) and the site keeps working. |
| 5 | Writable temp folder | PHP `sys_get_temp_dir()` holds a 60-second API cache (`im94-cache`) | Writable by default. If not, pages still work, just without the cache. |
| 6 | Files that are on the server but not in the repository | File Manager → `public_html` | `favicon.ico`, `apple-touch-icon.png`, `og-image-v3.jpg` and other icons stay in place. Deploying never deletes them; just confirm they exist. |
| 7 | Hostinger cache / CDN | hPanel → Performance → Cache Manager (and CDN if enabled) | Purge after each merge so visitors get the new pages at once. |
| 8 | Backup | hPanel → Files → Backups | Download a backup (or note the date of the latest automatic one) just before the first merge. |

## 2. What must keep working (verified locally on Apache 2.4 + PHP 8.3; check again live after each merge)

| Item | Package | Local result | Live check after merge |
|---|---|---|---|
| Google Analytics 4 (G-3NTYTRSCJ4) loads only after "Accept analytics" | unchanged | 29/29 consent tests pass | GA Realtime shows the visit after accepting; nothing before |
| Cookie banner and "Cookie settings" link in the footer | unchanged | pass | banner appears in a private window; footer link reopens it |
| Campaign tags (`utm_source`, `utm_medium`, `utm_campaign`) survive every redirect | 1 | pass (`/crypto.html?utm_…` → `/crypto?utm_…`; `news.html?id=…&utm_…` → article URL with the `utm_*` kept) | open a Telegram post link; GA Traffic acquisition shows `telegram / social` |
| Legacy links: every `/<page>.html` → 301 → `/<page>` (query kept) | 1 | pass for all pages | `/gold.html` redirects to `/gold` |
| Old story links `/news.html?id=<id>` → 301 → `/news/<headline>-<id>` | 1 | pass | an old Telegram story link opens the article page |
| Pages already indexed by Google keep working (same page, one 301 at most, then 200) | 1 | pass | Search Console → URL Inspection on 2–3 indexed URLs |
| `www.investormind94.com` → `investormind94.com` (path and query kept) | 1 | pass | `https://www.investormind94.com/gold` |
| `/sitemap.xml` and `/news-sitemap.xml` | 1 | pass, valid XML | open both; submit them in Search Console → Sitemaps |
| `/inc/`, `/tests/` and `/docs/` not reachable | 1 | 403 | `https://investormind94.com/inc/lib.php` → 403 |
| Unknown address → branded 404 page | 1 | pass | `/does-not-exist` |
| No layout shift on market pages (CLS) | 3 | desktop CLS failures 6 → 0 | PageSpeed Insights on `/` and `/crypto` |
| Intelligence pages read the existing intel service (CORS allows `investormind94.com` and `www`) | 2 | contract test 14/14 with data, no data, and service down; CLS 0 | `/liquidity` shows live Fed data; browser console has no CORS errors |

## 3. Merge order (stacked PRs) — one approval per step

The three PRs are stacked: #7 is based on #6, and #8 on #7. A local simulation of the full sequence merged cleanly
at every step, and the final result was identical to the #8 branch.

1. **Merge #6 into `main`** with **"Create a merge commit"**. Do **not** use Squash: a squashed #6 makes #7
   conflict (tested). Do not delete `web/pkg1-seo` yet.
2. Purge the Hostinger cache and run the live checks in section 2 for Package 1.
3. **Change #7's base to `main`** (PR page → Edit → base), confirm it shows only Package 3 changes, then merge with
   a merge commit. Purge the cache; check CLS and the pages.
4. **Change #8's base to `main`**, confirm it shows only Package 2 changes, then merge with a merge commit. Purge
   the cache; check the seven intelligence pages.
5. The branches can then be deleted.

## 4. Rollback

Each step is one merge commit. To undo one: GitHub → the merged PR → **Revert**, then merge the revert PR (Hostinger
redeploys `main`), and purge the cache. The previous production version is `1983892` (GA4 with consent banner).
