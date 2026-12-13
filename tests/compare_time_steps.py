"""Compare imaging duration at different time steps using the orbit CSV."""

import numpy as np
import pandas as pd

import imaging_opportunities as imaging


def main():
    track = pd.read_csv(imaging.ORBIT_FILE)
    times = pd.to_datetime(track.timestamp_utc, utc=True)
    seconds = (times - times.iloc[0]).dt.total_seconds().to_numpy()
    if len(seconds) < 2 or not np.all(np.diff(seconds) == 2):
        raise ValueError('This comparison expects the supplied two-second orbit track')
    finland = imaging.load_finland()
    longitude = np.unwrap(np.radians(track.longitude_deg.to_numpy()))
    print('The 1-second and some 5-second positions are linearly interpolated.')
    for step in (1, 2, 5, 10):
        sample_time = np.arange(0, seconds[-1] + 1, step)
        latitude = np.interp(sample_time, seconds, track.latitude_deg)
        longitude_sample = np.degrees(np.interp(sample_time, seconds, longitude))
        longitude_sample = (longitude_sample + 180) % 360 - 180
        altitude = np.interp(sample_time, seconds, track.altitude_m)
        sampled = pd.DataFrame({'latitude_deg': latitude,
                                'longitude_deg': longitude_sample,
                                'altitude_m': altitude})
        active = imaging.find_active_samples(sampled, finland)
        # The last sample is an endpoint, not another full time interval.
        duration = int(active[:-1].sum() * step)
        passes = int(np.count_nonzero(active & ~np.r_[False, active[:-1]]))
        print(f'{step} seconds: {duration} seconds ({duration / 60:.2f} minutes), {passes} passes')


if __name__ == '__main__':
    main()
