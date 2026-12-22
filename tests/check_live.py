"""Compare deployed public files byte-for-byte with the qualified Pages artifact."""
import json
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.robotparser import RobotFileParser
from urllib.parse import quote

BASE = "https://khalid-saqr.github.io/cerebro/"
ROBOTS = "https://khalid-saqr.github.io/robots.txt"
TRANSIENT_HTTP = {408, 425, 429, 500, 502, 503, 504}
RETRY_DELAYS = (2, 4, 8, 16, 30, 30)


def get(url):
    with urlopen(Request(url, headers={
        "User-Agent": "Cerebro release verification",
        "Cache-Control": "no-cache",
    }), timeout=30) as r:
        assert r.status == 200, (url, r.status)
        assert r.url.startswith(BASE) or (url == ROBOTS and r.url == ROBOTS), (
            "Unexpected redirect", url, r.url)
        assert "noindex" not in r.headers.get("X-Robots-Tag", "").lower(), url
        return r.read()


def fetch_verified(url, expected=None, *, deadline=None, sleep=time.sleep):
    """Allow bounded CDN propagation/recovery; never accept different bytes."""
    for attempt in range(len(RETRY_DELAYS) + 1):
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("Live verification time budget exceeded: " + url)
        try:
            data = get(url)
        except HTTPError as exc:
            # A missing expected publication asset can be a stale CDN response.
            # A missing host robots.txt is handled separately as before.
            if exc.code not in TRANSIENT_HTTP and not (
                exc.code == 404 and expected is not None
            ):
                raise
            problem = f"HTTP {exc.code}"
            retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
            delay = min(30, int(retry_after)) if retry_after.isdecimal() else 0
            error = exc
        except (URLError, TimeoutError, ConnectionError) as exc:
            problem = str(exc)
            delay = 0
            error = exc
        else:
            if expected is None or data == expected:
                return data
            problem = "deployed byte mismatch (possible stale CDN response)"
            delay = 0
            error = AssertionError("Deployed byte mismatch: " + url)

        if attempt == len(RETRY_DELAYS):
            raise RuntimeError(f"Live verification failed for {url}: {problem}") from error
        delay = max(delay, RETRY_DELAYS[attempt])
        if deadline is not None:
            delay = min(delay, max(0, deadline - time.monotonic()))
        print(f"Retry {attempt + 1}/{len(RETRY_DELAYS)} in {delay:g}s: "
              f"{url} ({problem})", flush=True)
        sleep(delay)


def main(root):
    root = Path(root).resolve()
    deadline = time.monotonic() + 600
    fetch_verified(BASE + "knowledge-graph.jsonld",
                   (root / "knowledge-graph.jsonld").read_bytes(), deadline=deadline)
    count = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name == ".nojekyll":
            continue
        rel = path.relative_to(root).as_posix()
        url = BASE + quote(rel.removesuffix("index.html") if rel.endswith("index.html") else rel, safe="/")
        fetch_verified(url, path.read_bytes(), deadline=deadline)
        count += 1

    rp = RobotFileParser()
    try:
        rp.parse(fetch_verified(ROBOTS, deadline=deadline).decode().splitlines())
    except HTTPError as exc:
        if exc.code not in (404, 410):
            raise
        rp.parse(["User-agent: *", "Allow: /"])

    # The wildcard policy also covers future crawler names. Test representative
    # search, AI retrieval, archival and social crawlers without impersonating them.
    agents=("Googlebot", "Googlebot-Image", "bingbot", "DuckDuckBot", "YandexBot",
            "Baiduspider", "Applebot", "Slurp", "PetalBot", "SeznamBot", "NaverBot",
            "OAI-SearchBot", "ChatGPT-User", "GPTBot", "Claude-SearchBot", "Claude-User",
            "ClaudeBot", "PerplexityBot", "Perplexity-User", "Amazonbot", "CCBot",
            "Bytespider", "GoogleOther", "FacebookExternalHit", "*")
    assert rp.default_entry is not None, "Host robots must have a wildcard group"
    for agent in agents:
        for rel in ("", "sitemap.xml", "sitemap-images.xml", "feed.xml", "llms.txt",
                    "publications.json", "knowledge-graph.jsonld", "assets/editorial.css"):
            assert rp.can_fetch(agent, BASE+rel), (agent, rel)
    catalog = json.loads((root / "publications.json").read_text())["articles"]
    for a in catalog:
        for agent in agents:
            for rel in ("", "article.jsonld", "article.md", "record.json"):
                assert rp.can_fetch(agent, a["url"]+rel), (agent, a["url"]+rel)
            if a["pdf"]:
                assert rp.can_fetch(agent, a["pdf"]), (agent, a["pdf"])
    print(f"PASS: {len(catalog)} live article packages; {count} deployed files match exact qualified bytes; host robots allows crawling (basic RobotFileParser check).")


if __name__ == "__main__":
    main(sys.argv[1])
