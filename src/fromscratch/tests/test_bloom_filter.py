"""Unit tests for ``CountingBloomFilter``."""

from __future__ import annotations

from django.test import TestCase

from src.fromscratch.bloom_filter import CountingBloomFilter


class BloomFilterTests(TestCase):
    def setUp(self) -> None:
        self.bloom = CountingBloomFilter(name="test", capacity=1_000, error_rate=0.01)
        self.bloom.clear()

    def test_no_false_negatives(self) -> None:
        items = [f"ip-{i}" for i in range(100)]
        self.bloom.add_many(items)
        for item in items:
            self.assertIn(item, self.bloom)

    def test_remove_undoes_add(self) -> None:
        self.bloom.add("foo")
        self.assertIn("foo", self.bloom)
        self.bloom.remove("foo")
        self.assertNotIn("foo", self.bloom)

    def test_false_positive_rate_under_target(self) -> None:
        added = {f"present-{i}" for i in range(500)}
        for item in added:
            self.bloom.add(item)

        # Probe with disjoint set
        probes = [f"probe-{i}" for i in range(10_000)]
        false_positives = sum(1 for p in probes if p in self.bloom)
        rate = false_positives / len(probes)
        # Allow some slack – the target was 1 %, we accept ≤ 3 %.
        self.assertLess(rate, 0.03, f"FPR too high: {rate:.4f}")

    def test_info_reports_correct_sizing(self) -> None:
        info = self.bloom.info
        self.assertEqual(info["capacity"], 1_000)
        self.assertEqual(info["error_rate_target"], 0.01)
        # Optimal k for n=1000, p=0.01 is ~7
        self.assertIn(info["hash_functions_k"], range(6, 9))
