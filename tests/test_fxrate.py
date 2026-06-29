"""Tests for fxrate.py - live rate caching and offline fallback (no network)."""

import unittest

import fxrate


class TestFxRate(unittest.TestCase):
    def setUp(self):
        # Reset the in-process cache; tests/__init__.py seeds it for other modules.
        fxrate._cache["rate"] = None
        fxrate._cache["ts"] = 0.0
        self._orig_fetch = fxrate._fetch_once
        self._orig_fallback = fxrate._FALLBACK_RATE

    def tearDown(self):
        fxrate._fetch_once = self._orig_fetch
        fxrate._FALLBACK_RATE = self._orig_fallback
        fxrate._cache["rate"] = None
        fxrate._cache["ts"] = 0.0

    def test_live_rate_used_and_cached(self):
        calls = []
        fxrate._fetch_once = lambda: (calls.append(1) or 1.45)
        self.assertEqual(fxrate.get_aud_rate(), 1.45)
        # Second call within TTL must serve from cache, not refetch.
        self.assertEqual(fxrate.get_aud_rate(), 1.45)
        self.assertEqual(len(calls), 1)

    def test_falls_back_to_env_when_fetch_fails(self):
        fxrate._fetch_once = lambda: None
        fxrate._FALLBACK_RATE = 1.50
        self.assertEqual(fxrate.get_aud_rate(), 1.50)

    def test_last_good_preferred_over_fallback(self):
        fxrate._fetch_once = lambda: 1.46
        self.assertEqual(fxrate.get_aud_rate(), 1.46)  # caches 1.46
        # Expire the cache and make the next fetch fail: keep last good, not fallback.
        fxrate._cache["ts"] = 0.0
        fxrate._fetch_once = lambda: None
        fxrate._FALLBACK_RATE = 9.99
        self.assertEqual(fxrate.get_aud_rate(), 1.46)


if __name__ == "__main__":
    unittest.main()
