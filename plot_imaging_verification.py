"""Plot an interrupted Finland imaging pass for visual verification."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

import imaging_opportunities as imaging

# This pass has two active periods separated by 38 seconds of inactivity.
START = '2027-01-02T16:51:20Z'
END = '2027-01-02T16:54:10Z'
RECTANGLE_TIMES = ['2027-01-02T16:51:56Z', '2027-01-02T16:52:18Z',
                   '2027-01-02T16:52:48Z', '2027-01-02T16:53:20Z']


def main():
    orbit = pd.read_csv(imaging.ORBIT_FILE)
    # Keep neighbouring samples to calculate the direction at each endpoint.
    start = pd.Timestamp(START) - pd.Timedelta(seconds=2)
    end = pd.Timestamp(END) + pd.Timedelta(seconds=2)
    times = pd.to_datetime(orbit.timestamp_utc, utc=True)
    track = orbit.loc[(times >= start) & (times <= end)].reset_index(drop=True)
    finland = imaging.load_finland()
    active = imaging.find_active_samples(track, finland)
    x, y = imaging.project_ground_track(track.latitude_deg.to_numpy(),
                                        track.longitude_deg.to_numpy())
    colors = ['#14804a' if value else '#bc3d35' for value in active]

    fig, axes = plt.subplots(1, 2, figsize=(14, 8), constrained_layout=True)
    fig.set_layout_engine('constrained', rect=(0, 0.04, 1, 0.95))
    for ax in axes:
        imaging.gpd.GeoSeries([finland], crs=3067).plot(
            ax=ax, facecolor='#e8eee4', edgecolor='#526254', linewidth=0.6)
        segments = [[(x[i], y[i]), (x[i + 1], y[i + 1])]
                    for i in range(1, len(track) - 2)]
        ax.add_collection(LineCollection(segments, colors=colors[1:-2], linewidths=2.4, zorder=3))
        ax.set_aspect('equal')
        ax.set_xlabel('Easting (km)')
        ax.set_ylabel('Northing (km)')
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value / 1000:.0f}'))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value / 1000:.0f}'))
        ax.grid(alpha=0.2)

    for timestamp in RECTANGLE_TIMES:
        matches = track.index[track.timestamp_utc == timestamp]
        if len(matches) != 1:
            raise ValueError(f'Missing footprint timestamp: {timestamp}')
        i = matches[0]
        rectangle = imaging.camera_rectangle(x[i], y[i], x[i + 1] - x[i - 1],
                                               y[i + 1] - y[i - 1], track.altitude_m.iloc[i])
        for ax in axes:
            ax.plot(*rectangle.exterior.xy, color=colors[i], linewidth=1.6, zorder=4)
            ax.scatter(x[i], y[i], color=colors[i], s=18, edgecolor='white', linewidth=0.4, zorder=5)
        axes[1].annotate(timestamp[11:19], (x[i], y[i]), xytext=(5, 6),
                         textcoords='offset points', fontsize=8, zorder=6)

    min_x, min_y, max_x, max_y = finland.bounds
    axes[0].set_xlim(min(min_x, min(x[1:-1])) - 80000, max(max_x, max(x[1:-1])) + 80000)
    axes[0].set_ylim(min_y - 70000, max(max_y, max(y[1:-1])) + 70000)
    axes[0].set_title('Finland and satellite ground track')
    # Zoom in on the two active intervals and the inactive gap between them.
    axes[1].set_xlim(50000, 590000)
    axes[1].set_ylim(6960000, 7570000)
    axes[1].set_title('Interrupted opportunity: 16:51–16:53 UTC')
    legend = [Patch(facecolor='#e8eee4', edgecolor='#526254', label='Finland boundary'),
              Line2D([0], [0], color='#14804a', lw=2, label='Imaging active'),
              Line2D([0], [0], color='#bc3d35', lw=2, label='Imaging inactive'),
              Line2D([0], [0], color='#555555', lw=1.5, label='Footprint outline')]
    axes[0].legend(handles=legend, loc='lower right', fontsize=9)
    fig.suptitle('Camera footprint and ground track — 2 January 2027', fontsize=15)
    fig.text(0.5, 0.01, 'Rectangles show selected two-second samples; labels are UTC. '
             'Finland boundary: NLS 2025, 1:1,000,000; map: EPSG:3067.',
             ha='center', fontsize=9)
    imaging.OUTPUT.mkdir(exist_ok=True)
    path = imaging.OUTPUT / 'imaging_verification.png'
    fig.savefig(path, dpi=180, bbox_inches='tight')
    plt.close(fig)
    print(f'Saved: {path}')
    for timestamp in RECTANGLE_TIMES:
        i = track.index[track.timestamp_utc == timestamp][0]
        print(timestamp, 'active' if active[i] else 'inactive')


if __name__ == '__main__':
    main()
