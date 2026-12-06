# Package 3 measurements, 6 Dec 2026

Lab measurements in Chromium (Playwright), every public page, four profiles. Metrics are read from the browser's own
APIs (LCP, layout shift, event timing for INP from real clicks on the menu and search, long tasks). Third-party
services (Google Fonts, TradingView, flag images, the Railway data API) were blocked identically in both runs, so the
numbers compare our own pages; real visitors also wait for those services. Field data (Chrome UX Report) is not yet
available for the site.

Profiles: desktop 1366x900; Android (Pixel 7) on slow 4G (150 ms, 1.6 Mbit/s) with 4x CPU slowdown; iPhone 13 size
(9 Mbit/s, 2x CPU); iPad Mini size.

| Profile | LCP median / worst | CLS median / worst | INP median / worst | Transfer median / worst |
|---|---|---|---|---|
| Desktop before | 148 / 192 ms | 0.037 / **0.284** | 104 / 176 ms | 65 / 102 KB |
| Desktop after | 128 / 196 ms | 0 / 0.037 | 80 / 136 ms | 21 / 30 KB |
| Android slow 4G before | 848 / 1104 ms | 0 / 0 | 56 / 96 ms | 65 / 102 KB |
| Android slow 4G after | 668 / 748 ms | 0 / 0 | 56 / 72 ms | 21 / 30 KB |
| iPhone before / after | 348 / 456 → 328 / 412 ms | 0 / 0 | 40 / 64 → 32 / 48 ms | 65 → 21 KB |
| Tablet before / after | 196 / 288 → 188 / 252 ms | 0 / 0 | 40 / 64 → 40 / 56 ms | 65 → 21 KB |

Pages over a Core Web Vitals target (LCP 2.5 s, INP 200 ms, CLS 0.1): before, 6 (desktop CLS: markets 0.284, UAE
0.194, heatmaps 0.145, screener 0.145, forex 0.126, home 0.113); after, none on any profile.
Horizontal scrolling: none before or after. JavaScript errors: none.

Accessibility (axe-core, WCAG 2 A/AA, 22 pages incl. 404): before 5 rules failing (breadcrumb links not distinguishable
on 20 pages, 5 unlabelled sliders, 3 filter bars with tab roles but no tabs, low-contrast "coming soon" text); after 0.
Internal links: 24 distinct, all 200 (icons are on the server, not in the repository).
