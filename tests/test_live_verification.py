"""Regression coverage for transient Pages/CDN failures and strict verification."""
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from check_live import BASE, ROBOTS, RETRY_DELAYS, fetch_verified

URL = BASE + "articles/example/"


def http(url, status, headers=None):
    return HTTPError(url, status, "test", headers, None)


class LiveVerificationTests(unittest.TestCase):
    def test_transient_503_recovers_on_same_file(self):
        with patch("check_live.get", side_effect=[http(URL, 503), b"exact"]) as get:
            sleep = Mock()
            self.assertEqual(fetch_verified(URL, b"exact", sleep=sleep), b"exact")
            self.assertEqual(get.call_count, 2)
            sleep.assert_called_once_with(2)

    def test_stale_404_and_mismatch_then_exact_bytes(self):
        with patch("check_live.get", side_effect=[http(URL, 404), b"stale", b"exact"]):
            self.assertEqual(fetch_verified(URL, b"exact", sleep=Mock()), b"exact")

    def test_persistent_mismatch_fails(self):
        with patch("check_live.get", return_value=b"stale") as get:
            with self.assertRaisesRegex(RuntimeError, "byte mismatch"):
                fetch_verified(URL, b"exact", sleep=Mock())
            self.assertEqual(get.call_count, len(RETRY_DELAYS) + 1)

    def test_persistent_503_fails_with_url(self):
        with patch("check_live.get", side_effect=http(URL, 503)):
            with self.assertRaisesRegex(RuntimeError, "HTTP 503") as ctx:
                fetch_verified(URL, b"exact", sleep=Mock())
            self.assertIn(URL, str(ctx.exception))

    def test_robots_missing_remains_distinct(self):
        with patch("check_live.get", side_effect=http(ROBOTS, 404)) as get:
            with self.assertRaises(HTTPError):
                fetch_verified(ROBOTS, sleep=Mock())
            get.assert_called_once_with(ROBOTS)

    def test_network_error_recovers(self):
        with patch("check_live.get", side_effect=[URLError("temporary"), b"exact"]):
            self.assertEqual(fetch_verified(URL, b"exact", sleep=Mock()), b"exact")

    def test_policy_violation_is_not_retried(self):
        with patch("check_live.get", side_effect=AssertionError("noindex")) as get:
            with self.assertRaises(AssertionError):
                fetch_verified(URL, b"exact", sleep=Mock())
            get.assert_called_once_with(URL)

    def test_retry_after_is_bounded(self):
        with patch("check_live.get", side_effect=[http(URL, 429, {"Retry-After": "120"}), b"exact"]):
            sleep = Mock()
            self.assertEqual(fetch_verified(URL, b"exact", sleep=sleep), b"exact")
            sleep.assert_called_once_with(30)


if __name__ == "__main__":
    unittest.main()
