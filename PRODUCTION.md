# Cerebro production operations

The production workflow is main-only and depends on the entire qualification job. Pull requests never deploy. Enable GitHub Pages once in repository Settings > Pages > Source > GitHub Actions (administrative permission required). Run the publishing workflow on main. Do not merge the reciprocal discovery bridges before the live verification job passes.

## Release acceptance

The release audit covers generated production and preview pages at 1440, 390 and 320 px, light/dark, axe WCAG 2/2.1/2.2 tagged rules, local browser asset budgets, canonical URLs, sitemap, original archive hashes and native HTML without scripting. Manual axe incomplete findings require human review. Automated checks are not WCAG certification; local performance is not field Core Web Vitals. The scholarly directory is excluded from indexing when empty. All six launch works are archival essays, not Scholar-eligible research papers.

Live verification compares every deployed file to the exact qualified artifact, checks host robots and rejects noindex response headers. If any check fails, do not activate reciprocal links; restore the last known good deployment if necessary.

## Search Console and Medium

Use the existing verified root URL-prefix property, or add the Cerebro prefix property. Submit only the live sitemap. Use the read-only monitor script for page and query metrics; results are private local files, never committed. Compare equal 28-day windows with finalized data. Average position is not a live rank. No credential is committed. Run with an authorised service-account credential provided locally; no account access is assumed. Use URL Inspection to verify index coverage and Google's selected canonical.

The six original Medium stories remain the historic origin. After live verification, the author may set the preferred canonical URL in Medium's story More settings > Advanced settings > Customize canonical link; do not change original dates or claim the Cerebro copies were historically published there. Review the canonical map before updating. Medium's account controls require author access. No automatic write to Medium.


## Search and AI discovery

Production emits the canonical HTML sitemap, a separate image sitemap, RSS with WebSub self/hub links, and a machine-readable reading guide linking each published article's canonical HTML, exact Markdown, JSON-LD, edition record and scholarly PDF when present. These are complementary public discovery surfaces, not duplicate editorial articles. Nonpublic builds do not advertise a production corpus. Project-path robots.txt is informational; the authoritative host-root policy remains open for all user agents and advertises both Cerebro sitemaps.

After the full Pages qualification and byte-for-byte live verification, the deploy workflow notifies IndexNow (using the existing public host verification file) and the WebSub hub. Article changes notify the affected canonical pages and index directories; site-wide compiler/template/data/asset changes notify the entire canonical sitemap. Manual workflow dispatch can notify the entire sitemap. A stale or different live sitemap suppresses notifications. Notification failures are recorded separately and do not reverse an otherwise successful deployment. HTTP receipt does not prove crawling, inclusion or ranking.

The root website's existing authorized Search Console workflow can submit the Cerebro sitemaps without copying credentials into this repository. If credentials are absent, use the verified root URL-prefix property to submit the URLs through Search Console. Other engines with separate webmaster portals may require account verification or manual submission. Do not use deprecated unauthenticated sitemap pings or Google's restricted Indexing API for ordinary editorial pages.

The live check tests the wildcard robots policy plus representative search, AI, archival and social crawler names and their access to the machine-readable resources. This is a policy check, not an impersonation of crawlers or evidence that any crawler visited. Discovery permission does not grant copyright licences or guarantee use in model training, answers, search rankings or citations. Monitor actual index coverage and referrals privately.
