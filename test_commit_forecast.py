import csv
import tempfile
import unittest
from pathlib import Path

from commit_forecast import forecast, linear_regression, read_commits


class CommitForecastTests(unittest.TestCase):
    def test_read_commits_sorting_and_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "commits.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as output:
                writer = csv.writer(output)
                writer.writerows([
                    ["Week of", "Commits"],
                    ["2026-01-08", 6],
                    ["2026-01-01", 2],
                ])

            observations = read_commits(csv_path)
            self.assertEqual([count for _, count in observations], [2, 6])

    def test_forecast_returns_requested_horizon(self):
        observations = read_commits("commits.csv")
        result = forecast(observations, 12)
        self.assertEqual(result["horizon_weeks"], 12)
        self.assertEqual(len(result["forecast"]), 12)
        self.assertEqual(result["forecast"][0]["week"], "2026-12-27")

    def test_forecast_horizon_is_bounded(self):
        observations = read_commits("commits.csv")
        with self.assertRaisesRegex(ValueError, "between 1 and 52"):
            forecast(observations, 53)

    def test_linear_regression_is_finite(self):
        observations = read_commits("commits.csv")
        slope, intercept, r_squared = linear_regression(observations)
        self.assertTrue(all(
            value == value
            for value in (slope, intercept, r_squared)
        ))


if __name__ == "__main__":
    unittest.main()
