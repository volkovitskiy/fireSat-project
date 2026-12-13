"""Estimate uncompressed camera data for each imaging opportunity and day."""

from decimal import Decimal, ROUND_CEILING
from pathlib import Path

import pandas as pd

import config

ROOT = Path(__file__).parent
RESULTS = ROOT / "results" / "imaging"
OPPORTUNITIES = RESULTS / "opportunities.csv"
ORBIT = ROOT / "data" / "selected_orbit_ground_track.csv"


def frames_before(seconds, frequency, frames_per_acquisition):
    """Count frames acquired from time zero up to, but not including, seconds."""
    # Decimal avoids rounding an acquisition just over a whole number.
    acquisitions = (Decimal(str(seconds)) * Decimal(str(frequency))).to_integral_value(
        rounding=ROUND_CEILING
    )
    return int(acquisitions) * frames_per_acquisition


def calculate_budget(opportunities, simulation_start, simulation_end):
    """Return budgets per opportunity and per simulation day."""
    frequency = config.ACQUISITION_FREQUENCY_HZ
    frames_per_acquisition = config.FRAMES_PER_ACQUISITION
    bits_per_frame = config.HORIZONTAL_RESOLUTION * config.VERTICAL_RESOLUTION * config.BIT_DEPTH
    if frequency <= 0 or frames_per_acquisition <= 0 or int(frames_per_acquisition) != frames_per_acquisition:
        raise ValueError("Acquisition frequency and whole frames per acquisition must be positive")
    if bits_per_frame <= 0 or bits_per_frame % 8:
        raise ValueError("Frame size must be a positive whole number of bytes")
    if simulation_end <= simulation_start:
        raise ValueError("Simulation end must be after its start")
    frame_bytes = bits_per_frame // 8
    day_length = pd.Timedelta(days=1)
    days = []
    day_start = simulation_start
    while day_start < simulation_end:
        day_end = min(day_start + day_length, simulation_end)
        days.append({"day": len(days) + 1, "imaging_opportunities": 0,
                     "imaging_duration_s": 0.0, "frames": 0,
                     "day_duration_s": (day_end - day_start).total_seconds()})
        day_start = day_end

    rows = []
    previous_end = simulation_start
    for opportunity in opportunities.itertuples(index=False):
        if pd.isna(opportunity.end_exclusive_utc):
            raise ValueError("An opportunity has no known end time")
        start = pd.to_datetime(opportunity.start_utc, utc=True)
        end = pd.to_datetime(opportunity.end_exclusive_utc, utc=True)
        if pd.isna(start) or pd.isna(end) or start < previous_end or end <= start or end > simulation_end:
            raise ValueError("Opportunities must be ordered, non-overlapping and within the simulation")
        duration = (end - start).total_seconds()
        if abs(duration - float(opportunity.duration_seconds)) > 1e-6:
            raise ValueError("Opportunity duration does not match its timestamps")
        frames = frames_before(duration, frequency, frames_per_acquisition)
        rows.append({"start_utc": opportunity.start_utc, "end_exclusive_utc": opportunity.end_exclusive_utc,
                     "duration_s": duration, "frames": frames, "data_mb": frames * frame_bytes / 1_000_000})

        # Count the opportunity on the day it starts. Split its time and frames
        # across days if it continues past a day boundary.
        start_day = (start - simulation_start) // day_length
        days[int(start_day)]["imaging_opportunities"] += 1
        current = start
        while current < end:
            index = int((current - simulation_start) // day_length)
            boundary = min(simulation_start + (index + 1) * day_length, simulation_end, end)
            days[index]["imaging_duration_s"] += (boundary - current).total_seconds()
            before = frames_before((current - start).total_seconds(), frequency, frames_per_acquisition)
            after = frames_before((boundary - start).total_seconds(), frequency, frames_per_acquisition)
            days[index]["frames"] += after - before
            current = boundary
        previous_end = end

    for day in days:
        day["data_mb"] = day["frames"] * frame_bytes / 1_000_000
        day["duty_cycle_percent"] = 100 * day["imaging_duration_s"] / day.pop("day_duration_s")
    opportunity_columns = ["start_utc", "end_exclusive_utc", "duration_s", "frames", "data_mb"]
    return pd.DataFrame(rows, columns=opportunity_columns), pd.DataFrame(days)


def main():
    opportunities = pd.read_csv(OPPORTUNITIES)
    timestamps = pd.read_csv(ORBIT, usecols=["timestamp_utc"])["timestamp_utc"]
    simulation_start = pd.to_datetime(timestamps.iloc[0], utc=True)
    simulation_end = pd.to_datetime(timestamps.iloc[-1], utc=True)
    per_opportunity, daily = calculate_budget(opportunities, simulation_start, simulation_end)
    per_opportunity.to_csv(RESULTS / "imaging_data_budget.csv", index=False)
    daily.to_csv(RESULTS / "daily_data_budget.csv", index=False)
    print(f"Frame size: {config.HORIZONTAL_RESOLUTION * config.VERTICAL_RESOLUTION * config.BIT_DEPTH // 8:,} bytes")
    print(f"Total: {daily.frames.sum():,} frames, {daily.data_mb.sum():.2f} MB")
    print(f"Results: {RESULTS}")


if __name__ == "__main__":
    main()
