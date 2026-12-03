import unittest
from benchmark.metrics.aggregate import aggregate

class MetricsTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(aggregate([])["resolved_rate"],0)

    def test_by_level(self):
        rows=[
            {"level":1,"resolved":True},
            {"level":1,"resolved":False},
            {"level":2,"resolved":True},
        ]
        result=aggregate(rows)
        self.assertEqual(result["attempted"],3)
        self.assertEqual(result["resolved"],2)
        self.assertEqual(result["by_level"]["1"]["resolved_rate"],0.5)
        self.assertEqual(result["by_level"]["2"]["resolved_rate"],1.0)

    def test_missing_resolved_is_failure(self):
        self.assertEqual(aggregate([{"level":3}])["resolved"],0)
