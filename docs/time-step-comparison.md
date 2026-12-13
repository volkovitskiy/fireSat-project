# Time-step comparison

The supplied 30-day ground track has positions every 2 seconds. For this check, positions at 1-second intervals were calculated by linearly interpolating the original latitude, unwrapped longitude, and altitude. The footprint intersection calculation was then run at both intervals.

| Parameter | 2 seconds | 1 second (interpolated) |
| --- | ---: | ---: |
| Imaging opportunities | 76 | 76 |
| Total imaging duration | 4,974 s | 4,975 s |
| Difference relative to 1-second result | 0.020% | Reference |

The 1-second estimate is 1 second longer, a difference of 1 / 4,975 x 100 = 0.020%. This is below the 1% criterion, so the existing 2-second step can be retained for this preliminary study.

This is a sampling comparison using an interpolated track, not a fully independent time-step convergence test of the orbit propagator. Interpolation does not add orbit information or prove that short opportunities between the original samples were captured. For stronger verification, export a separately propagated 1-second orbit track and rerun the analysis.

Run `python -m tests.compare_time_steps` to reproduce the comparison. The script also prints 5- and 10-second results.
