# Website tests (not served: /tests/ is blocked in .htaccess)

- `test_seo.py`: clean URLs, 301s, article pages, sitemaps, 404, robots, PHP/JS slug parity. Needs a local Apache + PHP
  (`tests/apache-test.conf`, DocumentRoot `/srv/im94site`) and the mock feed API (`python3 tests/mock_feed_api.py`).
- `test_seo_ga.js`: Google Analytics on clean URLs and article pages (Playwright, Chromium).
- `test_ga4_consent.js`: consent banner / Consent Mode / events (Playwright): `node tests/test_ga4_consent.js <site dir>`.
