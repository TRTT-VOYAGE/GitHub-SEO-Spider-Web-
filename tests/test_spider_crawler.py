import unittest

from spider.crawler import (
    CrawlConfig,
    CrawlError,
    FetchResult,
    ReadOnlyCrawler,
    _normalise_url,
)


class FakeFetcher:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def __call__(self, url, timeout, max_bytes):
        self.calls.append(url)
        return self.responses.get(url, FetchResult(404, {}, b""))


def config(**overrides):
    values = {
        "start_urls": ("https://example.com/",),
        "allowed_domains": ("example.com",),
        "max_pages": 10,
        "max_depth": 1,
        "delay_seconds": 1.0,
    }
    values.update(overrides)
    return CrawlConfig(**values)


def public_resolver(host):
    return ["93.184.216.34"]


class CrawlerSafetyTests(unittest.TestCase):
    def test_requires_explicit_start_and_allowlist(self):
        with self.assertRaises(CrawlError):
            CrawlConfig((), ("example.com",)).validate()
        with self.assertRaises(CrawlError):
            CrawlConfig(("https://example.com",), ()).validate()

    def test_rejects_non_allowlisted_start_url(self):
        with self.assertRaisesRegex(CrawlError, "not allowlisted"):
            config(start_urls=("https://evil.example/",)).validate()

    def test_rejects_credentials_ip_literal_and_nonstandard_port(self):
        for url in (
            "https://user:pass@example.com/",
            "http://127.0.0.1/",
            "https://example.com:8443/",
        ):
            with self.subTest(url=url), self.assertRaises(CrawlError):
                _normalise_url(url)

    def test_rejects_excessive_limits_and_fast_rate(self):
        for values in (
            {"max_pages": 51},
            {"max_depth": 4},
            {"delay_seconds": 0.1},
            {"timeout_seconds": 30},
            {"max_bytes_per_page": 1_000_001},
        ):
            with self.subTest(values=values), self.assertRaises(CrawlError):
                config(**values).validate()

    def test_private_dns_resolution_fails_closed(self):
        fetcher = FakeFetcher({})
        crawler = ReadOnlyCrawler(
            config(),
            fetcher=fetcher,
            resolver=lambda host: ["10.0.0.2"],
            sleeper=lambda seconds: None,
        )
        with self.assertRaisesRegex(CrawlError, "outside the explicit allowlist|non-public"):
            crawler.crawl()
        self.assertEqual(fetcher.calls, [])

    def test_robots_disallow_prevents_page_fetch(self):
        responses = {
            "https://example.com/robots.txt": FetchResult(
                200, {"content-type": "text/plain"},
                b"User-agent: *\nDisallow: /\n",
            )
        }
        fetcher = FakeFetcher(responses)
        result = ReadOnlyCrawler(
            config(), fetcher=fetcher, resolver=public_resolver,
            sleeper=lambda seconds: None,
        ).crawl()
        self.assertEqual(result["pages_scanned"], 0)
        self.assertEqual(len(result["blocked"]), 1)
        self.assertEqual(fetcher.calls, ["https://example.com/robots.txt"])

    def test_robots_server_error_fails_closed(self):
        fetcher = FakeFetcher({
            "https://example.com/robots.txt": FetchResult(503, {}, b"")
        })
        result = ReadOnlyCrawler(
            config(), fetcher=fetcher, resolver=public_resolver,
            sleeper=lambda seconds: None,
        ).crawl()
        self.assertEqual(result["pages_scanned"], 0)
        self.assertEqual(result["blocked"][0]["reason"], "ROBOTS_DISALLOW_OR_UNAVAILABLE")

    def test_404_robots_allows_crawl_and_extracts_seo_metadata(self):
        html = b"""<html><head><title>Example title</title>
        <meta name="description" content="A concise description">
        <link rel="canonical" href="https://example.com/canonical">
        </head><body><h1>Heading</h1><a href="/about">About</a>
        <a href="https://outside.test/private">Offsite</a></body></html>"""
        fetcher = FakeFetcher({
            "https://example.com/robots.txt": FetchResult(404, {}, b""),
            "https://example.com/": FetchResult(200, {"content-type": "text/html; charset=utf-8"}, html),
            "https://example.com/about": FetchResult(200, {"content-type": "text/html"}, b"<title>About</title>"),
        })
        result = ReadOnlyCrawler(
            config(), fetcher=fetcher, resolver=public_resolver,
            sleeper=lambda seconds: None,
        ).crawl()
        self.assertEqual(result["pages_scanned"], 2)
        first = result["pages"][0]
        self.assertEqual(first["title"], "Example title")
        self.assertTrue(first["meta_description_present"])
        self.assertEqual(first["canonical"], "https://example.com/canonical")
        self.assertEqual(first["h1_count"], 1)
        self.assertNotIn("https://outside.test/private", fetcher.calls)

    def test_non_html_is_not_parsed(self):
        fetcher = FakeFetcher({
            "https://example.com/robots.txt": FetchResult(404, {}, b""),
            "https://example.com/": FetchResult(200, {"content-type": "application/pdf"}, b"%PDF"),
        })
        result = ReadOnlyCrawler(
            config(), fetcher=fetcher, resolver=public_resolver,
            sleeper=lambda seconds: None,
        ).crawl()
        self.assertEqual(result["pages"][0]["status"], "SKIPPED_NON_HTML")

    def test_page_limit_is_enforced(self):
        fetcher = FakeFetcher({
            "https://example.com/robots.txt": FetchResult(404, {}, b""),
            "https://example.com/": FetchResult(
                200, {"content-type": "text/html"},
                b'<a href="/one">one</a><a href="/two">two</a>',
            ),
            "https://example.com/one": FetchResult(200, {"content-type": "text/html"}, b"one"),
            "https://example.com/two": FetchResult(200, {"content-type": "text/html"}, b"two"),
        })
        result = ReadOnlyCrawler(
            config(max_pages=2), fetcher=fetcher, resolver=public_resolver,
            sleeper=lambda seconds: None,
        ).crawl()
        self.assertEqual(result["pages_scanned"], 2)

    def test_redirect_is_not_followed_by_crawler(self):
        fetcher = FakeFetcher({
            "https://example.com/robots.txt": FetchResult(404, {}, b""),
            "https://example.com/": FetchResult(301, {"location": "https://other.test/"}, b""),
        })
        result = ReadOnlyCrawler(
            config(), fetcher=fetcher, resolver=public_resolver,
            sleeper=lambda seconds: None,
        ).crawl()
        self.assertEqual(result["pages"][0]["status"], "HTTP_ERROR")
        self.assertNotIn("https://other.test/", fetcher.calls)


if __name__ == "__main__":
    unittest.main()
