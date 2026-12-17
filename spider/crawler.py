"""Bounded, allowlist-only, read-only HTML crawler.

The crawler never submits forms, authenticates, changes remote content, follows
redirects, or writes to repositories. Network execution is opt-in at the CLI.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import time
import urllib.error
import urllib.request
from collections import deque
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Callable, Iterable
from urllib.parse import urldefrag, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser


class CrawlError(ValueError):
    """Raised when a crawl request violates the safety contract."""


@dataclass(frozen=True)
class FetchResult:
    status: int
    headers: dict[str, str]
    body: bytes


@dataclass(frozen=True)
class CrawlConfig:
    start_urls: tuple[str, ...]
    allowed_domains: tuple[str, ...]
    max_pages: int = 20
    max_depth: int = 1
    delay_seconds: float = 1.0
    timeout_seconds: float = 8.0
    max_bytes_per_page: int = 1_000_000
    user_agent: str = "TRTTVoyageSEOReadOnlySpider/0.1 (+https://trttvoyage.com/)"

    def validate(self) -> None:
        if not self.start_urls or not self.allowed_domains:
            raise CrawlError("at least one start URL and one explicit allowed domain are required")
        if not 1 <= self.max_pages <= 50:
            raise CrawlError("max_pages must be between 1 and 50")
        if not 0 <= self.max_depth <= 3:
            raise CrawlError("max_depth must be between 0 and 3")
        if self.delay_seconds < 1.0:
            raise CrawlError("delay_seconds must be at least 1.0")
        if not 1.0 <= self.timeout_seconds <= 20.0:
            raise CrawlError("timeout_seconds must be between 1 and 20")
        if not 1 <= self.max_bytes_per_page <= 1_000_000:
            raise CrawlError("max_bytes_per_page must be between 1 and 1000000")
        domain_pattern = re.compile(r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
        for domain in self.allowed_domains:
            if not domain or domain != domain.lower() or not domain_pattern.fullmatch(domain):
                raise CrawlError(f"invalid allowlisted domain: {domain!r}")
        for url in self.start_urls:
            _normalise_url(url)
            if not _host_is_allowed(urlsplit(url).hostname or "", self.allowed_domains):
                raise CrawlError(f"start URL host is not allowlisted: {url}")


def _normalise_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise CrawlError(f"only absolute HTTP(S) URLs are allowed: {url}")
    if parsed.username is not None or parsed.password is not None:
        raise CrawlError("URLs containing user information are forbidden")
    try:
        port = parsed.port
    except ValueError as exc:
        raise CrawlError("invalid URL port") from exc
    if port not in (None, 80, 443):
        raise CrawlError("non-standard URL ports are forbidden")
    try:
        ipaddress.ip_address(parsed.hostname)
    except ValueError:
        pass
    else:
        raise CrawlError("IP-literal URLs are forbidden")
    clean = urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path or "/", parsed.query, ""))
    return urldefrag(clean)[0]


def _host_is_allowed(host: str, domains: Iterable[str]) -> bool:
    host = host.lower().rstrip(".")
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def _resolve_public_addresses(host: str) -> list[str]:
    try:
        records = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise CrawlError(f"DNS resolution failed for {host}: {exc}") from exc
    addresses = sorted({record[4][0] for record in records})
    if not addresses:
        raise CrawlError(f"DNS returned no addresses for {host}")
    for address in addresses:
        if not ipaddress.ip_address(address).is_global:
            raise CrawlError(f"host resolves to a non-public address: {host}")
    return addresses


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


def urllib_fetch(url: str, timeout: float, max_bytes: int) -> FetchResult:
    """Fetch one URL without following redirects and with a strict body cap."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TRTTVoyageSEOReadOnlySpider/0.1 (+https://trttvoyage.com/)",
            "Accept": "text/html, text/plain;q=0.8",
        },
        method="GET",
    )
    opener = urllib.request.build_opener(_NoRedirect())
    try:
        response = opener.open(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        return FetchResult(exc.code, {k.lower(): v for k, v in exc.headers.items()}, b"")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise CrawlError(f"request failed for {url}: {exc}") from exc
    with response:
        headers = {k.lower(): v for k, v in response.headers.items()}
        length = headers.get("content-length")
        if length and length.isdigit() and int(length) > max_bytes:
            raise CrawlError(f"response exceeds configured byte cap: {url}")
        body = response.read(max_bytes + 1)
        if len(body) > max_bytes:
            raise CrawlError(f"response exceeds configured byte cap: {url}")
        return FetchResult(response.status, headers, body)


class _SEOParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.h1_count = 0
        self.links: list[str] = []
        self._in_title = False
        self._in_h1 = False
        self._title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "") for key, value in attrs}
        tag = tag.lower()
        if tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.h1_count += 1
            self._in_h1 = True
        elif tag == "meta" and values.get("name", "").lower() == "description":
            self.description = values.get("content", "").strip()
        elif tag == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonical = values.get("href", "").strip()
        elif tag == "a" and values.get("href") and len(self.links) < 100:
            self.links.append(values["href"])

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False
        elif tag.lower() == "h1":
            self._in_h1 = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)

    def finish(self) -> None:
        self.title = " ".join(" ".join(self._title_parts).split())


class ReadOnlyCrawler:
    """Small breadth-first crawler with robots, origin allowlist and hard limits."""

    def __init__(
        self,
        config: CrawlConfig,
        fetcher: Callable[[str, float, int], FetchResult] = urllib_fetch,
        resolver: Callable[[str], list[str]] = _resolve_public_addresses,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        config.validate()
        self.config = config
        self.fetcher = fetcher
        self.resolver = resolver
        self.sleeper = sleeper
        self._last_request_at: float | None = None
        self._robots_cache: dict[str, RobotFileParser | None | bool] = {}

    def _safe_url(self, url: str) -> str:
        normalised = _normalise_url(url)
        parsed = urlsplit(normalised)
        host = parsed.hostname or ""
        if not _host_is_allowed(host, self.config.allowed_domains):
            raise CrawlError(f"URL host is outside the explicit allowlist: {host}")
        addresses = self.resolver(host)
        if not addresses:
            raise CrawlError(f"DNS returned no addresses for {host}")
        for address in addresses:
            if not ipaddress.ip_address(address).is_global:
                raise CrawlError(f"host resolves to a non-public address: {host}")
        return normalised

    def _request(self, url: str) -> FetchResult:
        if self._last_request_at is not None:
            elapsed = time.monotonic() - self._last_request_at
            if elapsed < self.config.delay_seconds:
                self.sleeper(self.config.delay_seconds - elapsed)
        self._last_request_at = time.monotonic()
        return self.fetcher(url, self.config.timeout_seconds, self.config.max_bytes_per_page)

    def _robots_for(self, page_url: str) -> RobotFileParser | None:
        parsed = urlsplit(page_url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin in self._robots_cache:
            return self._robots_cache[origin]
        robots_url = origin + "/robots.txt"
        try:
            self._safe_url(robots_url)
            result = self._request(robots_url)
        except CrawlError:
            self._robots_cache[origin] = False
            return False
        if result.status == 404:
            self._robots_cache[origin] = None
            return None
        if not 200 <= result.status < 300:
            self._robots_cache[origin] = False
            return False
        parser = RobotFileParser()
        parser.set_url(robots_url)
        parser.parse(result.body.decode("utf-8", errors="replace").splitlines())
        self._robots_cache[origin] = parser
        return parser

    def _robots_allowed(self, url: str) -> bool:
        rules = self._robots_for(url)
        if rules is False:
            return False
        if rules is None:
            return True
        return rules.can_fetch(self.config.user_agent, url)

    def crawl(self) -> dict[str, object]:
        queue = deque((self._safe_url(url), 0) for url in self.config.start_urls)
        visited: set[str] = set()
        pages: list[dict[str, object]] = []
        blocked: list[dict[str, str]] = []

        while queue and len(pages) < self.config.max_pages:
            url, depth = queue.popleft()
            if url in visited:
                continue
            visited.add(url)
            if not self._robots_allowed(url):
                blocked.append({"url": url, "reason": "ROBOTS_DISALLOW_OR_UNAVAILABLE"})
                continue

            try:
                result = self._request(url)
            except CrawlError as exc:
                pages.append({"url": url, "status": "FETCH_ERROR", "error": str(exc)})
                continue

            content_type = result.headers.get("content-type", "").split(";", 1)[0].strip().lower()
            record: dict[str, object] = {
                "url": url,
                "http_status": result.status,
                "content_type": content_type or "NOT_PROVIDED",
            }
            if not 200 <= result.status < 300:
                record["status"] = "HTTP_ERROR"
                pages.append(record)
                continue
            if content_type != "text/html":
                record["status"] = "SKIPPED_NON_HTML"
                pages.append(record)
                continue

            parser = _SEOParser()
            try:
                parser.feed(result.body.decode("utf-8", errors="replace"))
                parser.finish()
            except Exception:
                record["status"] = "HTML_PARSE_ERROR"
                pages.append(record)
                continue

            canonical = urljoin(url, parser.canonical) if parser.canonical else ""
            record.update({
                "status": "ANALYSED",
                "title": parser.title,
                "title_present": bool(parser.title),
                "meta_description": parser.description,
                "meta_description_present": bool(parser.description),
                "canonical": canonical,
                "canonical_present": bool(canonical),
                "h1_count": parser.h1_count,
            })
            pages.append(record)

            if depth >= self.config.max_depth:
                continue
            for href in parser.links:
                candidate = urljoin(url, href)
                try:
                    candidate = self._safe_url(candidate)
                except CrawlError:
                    continue
                if candidate not in visited and all(candidate != item[0] for item in queue):
                    queue.append((candidate, depth + 1))

        return {
            "schema_version": "1.0.0",
            "mode": "READ_ONLY_AUDIT",
            "network_execution": True,
            "pages_scanned": len(pages),
            "pages": pages,
            "blocked": blocked,
            "limits": {
                "max_pages": self.config.max_pages,
                "max_depth": self.config.max_depth,
                "delay_seconds": self.config.delay_seconds,
                "timeout_seconds": self.config.timeout_seconds,
                "max_bytes_per_page": self.config.max_bytes_per_page,
            },
            "limitations": [
                "No JavaScript rendering; only server-delivered HTML is inspected.",
                "Redirects are not followed.",
                "This report is diagnostic and does not guarantee search ranking or SEO outcomes.",
                "No remote content is modified and no repository write is performed.",
            ],
        }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bounded, allowlist-only, read-only SEO spider")
    parser.add_argument("--start-url", action="append", default=[], help="Explicit start URL; repeat as needed")
    parser.add_argument("--allow-domain", action="append", default=[], help="Explicit hostname allowlist; repeat as needed")
    parser.add_argument("--run", action="store_true", help="Opt in to network requests; without this flag only a plan is printed")
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--max-depth", type=int, default=1)
    parser.add_argument("--delay-seconds", type=float, default=1.0)
    parser.add_argument("--timeout-seconds", type=float, default=8.0)
    parser.add_argument("--max-bytes-per-page", type=int, default=1_000_000)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    config = CrawlConfig(
        start_urls=tuple(args.start_url),
        allowed_domains=tuple(domain.lower() for domain in args.allow_domain),
        max_pages=args.max_pages,
        max_depth=args.max_depth,
        delay_seconds=args.delay_seconds,
        timeout_seconds=args.timeout_seconds,
        max_bytes_per_page=args.max_bytes_per_page,
    )
    try:
        config.validate()
        if not args.run:
            print(json.dumps({
                "mode": "PLAN_ONLY",
                "network_execution": False,
                "start_urls": list(config.start_urls),
                "allowed_domains": list(config.allowed_domains),
                "limits": {
                    "max_pages": config.max_pages,
                    "max_depth": config.max_depth,
                    "delay_seconds": config.delay_seconds,
                },
                "instruction": "Add --run only after confirming the target and allowlist.",
            }, indent=2))
            return 0
        print(json.dumps(ReadOnlyCrawler(config).crawl(), indent=2))
        return 0
    except CrawlError as exc:
        print(json.dumps({"mode": "BLOCKED", "error": str(exc)}, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
