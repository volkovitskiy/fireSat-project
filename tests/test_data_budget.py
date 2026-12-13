"""Check data-budget totals and intervals that cross a simulation day."""

import unittest
from unittest.mock import patch

import pandas as pd

import data_budget


class DataBudgetTests(unittest.TestCase):
    def test_interval_crosses_day_boundary(self):
        start = pd.Timestamp('2026-01-01T12:00:00Z')
        end = start + pd.Timedelta(days=2)
        opportunities = pd.DataFrame([{
            'start_utc': '2026-01-02T11:59:57Z',
            'end_exclusive_utc': '2026-01-02T12:00:05Z',
            'duration_seconds': 8,
        }])
        with patch.object(data_budget.config, 'ACQUISITION_FREQUENCY_HZ', 0.5):
            frames, daily = data_budget.calculate_budget(opportunities, start, end)
        self.assertEqual(frames.frames.tolist(), [4])
        self.assertEqual(daily.imaging_opportunities.tolist(), [1, 0])
        self.assertEqual(daily.imaging_duration_s.tolist(), [3, 5])
        # Acquisitions occur at offsets 0, 2, 4 and 6 seconds.
        self.assertEqual(daily.frames.tolist(), [2, 2])
        self.assertEqual(daily.data_mb.sum(), frames.data_mb.sum())

    def test_partial_final_day_uses_its_actual_duration(self):
        start = pd.Timestamp('2026-01-01T00:00:00Z')
        end = start + pd.Timedelta(days=1, hours=12)
        opportunities = pd.DataFrame([{
            'start_utc': '2026-01-02T01:00:00Z',
            'end_exclusive_utc': '2026-01-02T02:00:00Z',
            'duration_seconds': 3600,
        }])
        _, daily = data_budget.calculate_budget(opportunities, start, end)
        self.assertAlmostEqual(daily.duty_cycle_percent.iloc[1], 100 / 12)


if __name__ == '__main__':
    unittest.main()
