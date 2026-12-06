# Staging deployment — never merge this branch

Deploy `staging/hostinger-dec06` only to `staging.investormind94.com` on the existing hosting plan, using a separate document root. Do not point the production deployment at this branch. Require hPanel directory/site password protection before making the staging deployment accessible. Do not store passwords in Git.

The snapshot includes the stacked SEO, performance and intelligence changes. Analytics already checks the production hostname; staging has a deny-all robots.txt and X-Robots-Tag. The staging .htaccess refuses other hosts when rewriting is available. Canonical metadata still refers to production.

Verify:
1. Unauthenticated staging request is denied; authenticated HTTPS works.
2. GET /_hostinger-check/legacy.html?utm_source=compatibility returns 301, then /_hostinger-check/result returns JSON with pass:true.
3. GET /crypto.html?utm_source=compatibility redirects to /crypto with the campaign intact.
4. Select a real story from the existing feed, then test the legacy ID URL, canonical article URL, metadata, original source, and actual 200/404/503 behavior.
5. Check /sitemap.xml and /news-sitemap.xml return valid XML. Check noindex headers and that no analytics requests are sent.
6. Validate the seven intelligence pages against the existing Railway API. No new service required.

The probe performs only two bounded requests to fixed public HTTPS endpoints; no credentials or data bodies are exposed. Do not merge the staging guard, probe, robots.txt or staging redirect changes into main. Remove the probe from staging when compatibility checks finish.
