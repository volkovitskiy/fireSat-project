"""Find when the nadir camera footprint intersects Finland."""

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import CRS
from shapely.geometry import Polygon
from shapely.prepared import prep

import config
from footprint import calculate_footprint

ROOT = Path(__file__).parent
ORBIT_FILE = ROOT / "data" / "selected_orbit_ground_track.csv"
BOUNDARY_FILE = ROOT / "data/finland_boundary/maakunnat_2025_milj.shp"
OUTPUT = ROOT / "results" / "imaging"


def load_finland():
    """Combine the 19 regional polygons into a single Finland geometry."""
    regions = gpd.read_file(BOUNDARY_FILE).to_crs(epsg=3067)
    return regions.geometry.union_all()


def project_ground_track(latitudes, longitudes):
    """Project spherical geocentric directions onto the Finland map.

    Intersect each radial direction with the GRS80 ellipsoid, then convert
    its geocentric latitude to ellipsoidal latitude. Longitude is unchanged.
    """
    # Convert the spherical ground direction to a latitude on the map ellipsoid.
    ellipsoid = CRS.from_epsg(3067).ellipsoid
    flattening = 1 / ellipsoid.inverse_flattening
    eccentricity_squared = 2 * flattening - flattening**2
    latitude = np.radians(latitudes)
    geodetic = np.degrees(
        np.arctan2(np.sin(latitude), (1 - eccentricity_squared) * np.cos(latitude))
    )
    points = gpd.GeoSeries(gpd.points_from_xy(longitudes, geodetic), crs="EPSG:4326")
    projected = points.to_crs(epsg=3067)
    return projected.x.to_numpy(), projected.y.to_numpy()


def camera_rectangle(x, y, dx, dy, altitude):
    """Build a rectangle centred at x, y and aligned with ground travel."""
    direction_length = np.hypot(dx, dy)
    if not np.isfinite(direction_length) or direction_length == 0:
        raise ValueError("Cannot determine ground-track direction")
    along_x, along_y = dx / direction_length, dy / direction_length
    across_x, across_y = along_y, -along_x
    _, _, _, _, corners = calculate_footprint(
        altitude,
        config.PIXEL_PITCH,
        config.FOCAL_LENGTH,
        config.HORIZONTAL_RESOLUTION,
        config.VERTICAL_RESOLUTION,
    )
    return Polygon(
        [
            (
                x + across * across_x + along * along_x,
                y + across * across_y + along * along_y,
            )
            for across, along in corners
        ]
    )


def find_active_samples(track, finland):
    x, y = project_ground_track(
        track.latitude_deg.to_numpy(), track.longitude_deg.to_numpy()
    )
    x, y = np.asarray(x), np.asarray(y)
    active = np.zeros(len(track), dtype=bool)
    if len(track) < 2:
        raise ValueError("At least two ground-track positions are needed")

    # Only examine centres close enough to reach Finland with the footprint.
    # The extra margin accounts for local projection scale near Finland.
    max_altitude = track.altitude_m.max()
    _, width, length, _, _ = calculate_footprint(
        max_altitude,
        config.PIXEL_PITCH,
        config.FOCAL_LENGTH,
        config.HORIZONTAL_RESOLUTION,
        config.VERTICAL_RESOLUTION,
    )
    margin = np.hypot(width, length) / 2 * 1.2
    min_x, min_y, max_x, max_y = finland.bounds
    candidates = np.flatnonzero(
        np.isfinite(x)
        & np.isfinite(y)
        & (x >= min_x - margin)
        & (x <= max_x + margin)
        & (y >= min_y - margin)
        & (y <= max_y + margin)
    )
    prepared_finland = prep(finland)
    for i in candidates:
        # Neighbouring ground positions show the direction of travel.
        before = max(0, i - 1)
        after = min(len(track) - 1, i + 1)
        rectangle = camera_rectangle(
            x[i],
            y[i],
            x[after] - x[before],
            y[after] - y[before],
            track.altitude_m.iloc[i],
        )
        active[i] = prepared_finland.intersects(rectangle)
    return active


def find_opportunities(track, active):
    """Group consecutive active samples into imaging intervals."""
    intervals = []
    start = None
    for i, is_active in enumerate(active):
        if is_active and start is None:
            start = i
        elif not is_active and start is not None:
            intervals.append(
                (
                    track.timestamp_utc.iloc[start],
                    track.timestamp_utc.iloc[i],
                    (track.time.iloc[i] - track.time.iloc[start]).total_seconds(),
                    start == 0,
                    False,
                )
            )
            start = None
    if start is not None:
        # The true end is outside the available data.
        intervals.append((track.timestamp_utc.iloc[start], "", None, start == 0, True))
    return intervals


def main():
    track = pd.read_csv(ORBIT_FILE)
    track["time"] = pd.to_datetime(track.timestamp_utc, utc=True)
    if (
        track.time.isna().any()
        or not track.time.is_monotonic_increasing
        or track.time.duplicated().any()
    ):
        raise ValueError("Timestamps must be valid, unique and in increasing order")
    if track[["latitude_deg", "longitude_deg", "altitude_m"]].isna().any().any():
        raise ValueError("Ground-track positions and altitudes must not be missing")
    if (
        len(track) < 2
        or (track.time.diff().dropna() != track.time.diff().iloc[1]).any()
    ):
        raise ValueError("Ground-track samples must have a regular time interval")
    positions = track[["latitude_deg", "longitude_deg", "altitude_m"]].to_numpy()
    if not np.isfinite(positions).all() or (track.altitude_m <= 0).any():
        raise ValueError("Positions must be finite and altitudes must be positive")
    if (track.latitude_deg.abs() > 90).any() or (track.longitude_deg.abs() > 180).any():
        raise ValueError("Latitude and longitude must be in degrees")
    finland = load_finland()
    active = find_active_samples(track, finland)
    OUTPUT.mkdir(exist_ok=True)
    pd.DataFrame(
        {"timestamp_utc": track.timestamp_utc, "payload_active": active}
    ).to_csv(OUTPUT / "payload_activity.csv", index=False)
    intervals = find_opportunities(track, active)
    columns = ["start_utc", "end_exclusive_utc", "duration_seconds",
               "start_at_data_boundary", "end_after_data"]
    pd.DataFrame(intervals, columns=columns).to_csv(
        OUTPUT / "opportunities.csv", index=False
    )
    print(f"Samples: {len(track):,}; active samples: {active.sum():,}")
    print(f"Imaging opportunities: {len(intervals)}; results: {OUTPUT}")


if __name__ == "__main__":
    main()
