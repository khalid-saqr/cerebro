# Pass 1 qualification record

Original local execution: Python compiler and Pandoc 3.1.11.1, Chromium via Playwright.

- 15 unit/integration tests passed: deterministic output, immutable slug/date/ID, revisions, valid Markdown/MathML/footnotes/tables/code, draft exclusion, required scholarly abstract, duplicate/unknown metadata rejection, unsafe link and figure checks, raw script escaping, output preservation on invalid input, RTL direction, empty production build.
- 24 in-memory visual browser combinations passed: 4 pages × 3 widths (1440, 390, 320) × light/dark. JavaScript disabled. Single H1, no page overflow, image loads, math and abstract present, keyboard skip-link focus. This was not an HTTP browser test: the local browser policy blocked file and localhost navigation. CI includes actual HTTP browser tests. Screenshots show synthetic fixtures, not published articles.
- The previously prepared source is being integrated into the newly created independent repository. The author and VascuQuest repositories are not modified. GitHub Actions is the authoritative check on the repository revision.
- Public release remains disabled, with no deployment workflow. Full semantic graph, scholarly PDF/bibliographic package, formal accessibility audit and live indexing remain assigned to Passes 2 and 3.
