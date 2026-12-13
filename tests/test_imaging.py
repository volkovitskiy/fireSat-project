"""Tests for Finland footprint intersections and imaging passes."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from shapely.geometry import box

import imaging_opportunities as imaging


class ImagingTests(unittest.TestCase):
    def active_at(self, finland):
        # The middle sample moves north, with a footprint 86 x 64.5 km.
        track = pd.DataFrame({"latitude_deg": [-1, 0, 1],
                              "longitude_deg": [0, 0, 0],
                              "altitude_m": [450000] * 3})
        with patch.object(imaging, "project_ground_track", return_value=(
                np.array([0, 0, 0]), np.array([-1000, 0, 1000]))):
            return imaging.find_active_samples(track, finland)[1]

    def test_footprint_inside_finland(self):
        self.assertTrue(self.active_at(box(-100000, -100000, 100000, 100000)))

    def test_footprint_partially_intersects_finland(self):
        self.assertTrue(self.active_at(box(-10000, -10000, 10000, 10000)))

    def test_ground_track_outside_but_footprint_intersects(self):
        self.assertTrue(self.active_at(box(10000, -10000, 50000, 10000)))

    def test_footprint_outside_finland(self):
        self.assertFalse(self.active_at(box(100000, 100000, 200000, 200000)))

    def intervals(self, states):
        time = pd.date_range('2026-01-01', periods=len(states), freq='2s', tz='UTC')
        track = pd.DataFrame({"time": time, "timestamp_utc": time.astype(str)})
        return imaging.find_opportunities(track, states)

    def test_consecutive_samples_form_one_pass(self):
        intervals = self.intervals([False, True, True, False])
        self.assertEqual(len(intervals), 1)
        self.assertEqual(intervals[0][2], 4)

    def test_separated_periods_form_two_passes(self):
        intervals = self.intervals([False, True, False, True, False])
        self.assertEqual(len(intervals), 2)
        self.assertEqual([item[2] for item in intervals], [2, 2])


if __name__ == '__main__':
    unittest.main()
