# Pass 2 — Scholarly publishing and semantic intelligence

Review-only, building on Pass 1 commit d582d20e4af65b0f4c66575f51a80c8eaaaf0621 (GitHub Actions 48049013130 passed). No author or VascuQuest repository changes and no deployment.

Acceptance gates:
- Existing compiler tests plus canonical identity, reference validation, graph isolation and JSON escaping.
- Three synthetic fixture packages with HTML, exact Markdown, JSON-LD, BibTeX, RIS, record JSON and four raster image variants each. The formal working-paper fixture alone receives Highwire tags and a searchable, size-bounded PDF.
- Global and independently closed page graphs; official Schema.org class/domain/range qualification; exact topical navigation and author graph connection verified with reviewed source registry.
- RSS, closed production sitemap, publication index, subject and scholarly directories and machine-readable discovery.
- Browser checks across six pages × three viewports × two appearances, with JavaScript disabled, on real HTTP.
- No production fixtures, no live release, no Scholar or SEO ranking promise. Actual indexed scholarly works require genuine manuscripts and search-engine acceptance. External DOI registration is out of scope until an actual record exists.

CI is authoritative for this revision. Inspect the scholarly PDF and image evidence in its artifact before final qualification. Full accessibility and deployment verification are Pass 3 gates.
