"""Compare 0.5-second and 2-second footprint spacing over Finland."""

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

import imaging_opportunities as imaging

# Eight seconds during the active part of the pass on 2 January 2027.
START = pd.Timestamp('2027-01-02T16:52:48Z')
DURATION = 8


def main():
    orbit = pd.read_csv(imaging.ORBIT_FILE)
    times = pd.to_datetime(orbit.timestamp_utc, utc=True)
    nearby = orbit[(times >= START - pd.Timedelta(seconds=2)) &
                   (times <= START + pd.Timedelta(seconds=DURATION + 2))].copy()
    nearby_time = pd.to_datetime(nearby.timestamp_utc, utc=True)
    seconds = (nearby_time - START).dt.total_seconds().to_numpy()
    # Include one neighbour at each end for the direction of travel.
    offsets = np.arange(-0.5, DURATION + 1, 0.5)
    longitude = np.unwrap(np.radians(nearby.longitude_deg.to_numpy()))
    interpolated = pd.DataFrame({
        'latitude_deg': np.interp(offsets, seconds, nearby.latitude_deg),
        'longitude_deg': (np.degrees(np.interp(offsets, seconds, longitude)) + 180) % 360 - 180,
        'altitude_m': np.interp(offsets, seconds, nearby.altitude_m),
    })
    finland = imaging.load_finland()
    active = imaging.find_active_samples(interpolated, finland)
    x, y = imaging.project_ground_track(interpolated.latitude_deg.to_numpy(),
                                        interpolated.longitude_deg.to_numpy())
    rectangles = []
    for i in range(1, len(offsets) - 1):
        rectangles.append(imaging.camera_rectangle(
            x[i], y[i], x[i + 1] - x[i - 1], y[i + 1] - y[i - 1],
            interpolated.altitude_m.iloc[i]))
    if not all(active[1:-1]):
        raise ValueError('Selected samples are not all inside an imaging opportunity')

    fig, axes = plt.subplots(1, 2, figsize=(13, 7), constrained_layout=True)
    for ax, step, title in zip(axes, (4, 1), ('2-second spacing', '0.5-second spacing')):
        gpd.GeoSeries([finland], crs=3067).plot(
            ax=ax, facecolor='#e8eee4', edgecolor='#526254', linewidth=0.8)
        for rectangle in rectangles[::step]:
            ax.plot(*rectangle.exterior.xy, color='#14795a', linewidth=1.0, alpha=0.65)
        ax.plot(x[1:-1], y[1:-1], color='#bd3d35', linewidth=2, label='Ground track')
        ax.scatter(x[1:-1:step], y[1:-1:step], s=18, color='#bd3d35', zorder=5)
        bounds = np.array([rectangle.bounds for rectangle in rectangles])
        ax.set_xlim(bounds[:, 0].min() - 15000, bounds[:, 2].max() + 15000)
        ax.set_ylim(bounds[:, 1].min() - 15000, bounds[:, 3].max() + 15000)
        ax.set_aspect('equal')
        ax.set_title(f'{title} ({len(rectangles[::step])} footprints)')
        ax.set_xlabel('Easting (km)')
        ax.set_ylabel('Northing (km)')
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value / 1000:.0f}'))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value / 1000:.0f}'))
        ax.grid(alpha=0.2)
    fig.suptitle('Camera footprint spacing during one active pass', fontsize=15)
    fig.legend(handles=[Patch(facecolor='#e8eee4', edgecolor='#526254', label='Finland'),
                        Line2D([0], [0], color='#14795a', label='Camera footprints'),
                        Line2D([0], [0], color='#bd3d35', marker='o', label='Ground track / image centre')],
               loc='outside lower center', ncol=3)
    path = imaging.OUTPUT / 'footprint_spacing_0_5s.png'
    fig.savefig(path, dpi=180)
    plt.close(fig)
    print(f'Saved: {path}')
    print('0.5-second footprints: 17; 2-second footprints: 5; window: 16:52:48–16:52:56 UTC')
    print('Positions between original two-second samples are linearly interpolated.')


if __name__ == '__main__':
    main()
