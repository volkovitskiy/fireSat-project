# Input parameters

Edit [config.py](../config.py) to change the mission and study inputs. The values below describe the current baseline.

| Parameter | Value | Status |
| --- | --- | --- |
| Orbit altitude | 450 km | Selected |
| Payload | INO EXARA | Selected |
| Horizontal resolution | 1024 px | Baseline |
| Vertical resolution | 768 px | Baseline |
| GSD | 84 m | Calculated under optical assumptions |
| Swath width | 86.02 km | Calculated |
| Along-track footprint length | 64.51 km | Calculated |
| Footprint area | 5,549.06 km^2 | Calculated |
| Spectral bands | 2 | Mission requirement |
| Bit depth | 16 bit | Supported assumption |
| Frames per acquisition | 1 | Assumption |
| Minimum image overlap | 20% | Requirement |
| Ground-track speed | 7,000 m/s | Approximation |
| Required usable rows per band | 209 | Calculated requirement |
| Acquisition frequency | 0.5 Hz | Assumption |
| Pointing mode | Nadir | Assumption |
| Observation area | Finland | Mission definition |
| Simulation duration | 30 days | Selected |

The nadir GSD is estimated from altitude × pixel pitch / focal length, using a 14 µm pixel pitch and 75 mm focal length. Swath and footprint length are estimated by multiplying the GSD by the horizontal and vertical pixel counts. The area is width multiplied by length. The footprint is a flat rectangle centred on the subsatellite point and aligned with the direction of travel. These dimensions will change when their inputs change; the model does not calculate latitude or longitude.

The radiometric study also uses configurable wavelengths, temperatures, thresholds and fire-area samples. It assumes perfect optics and no atmospheric losses. The imaging-duration calculation still uses the full detector height (768 rows) for its preliminary footprint. The calculated required rows, frames per acquisition and acquisition frequency do not change this preliminary footprint or duration. The radiometric model calculates a two-band brightness-temperature difference; acquisition frequency, bit depth, payload, pointing mode, location and simulation duration are mission inputs and do not yet affect that calculation.

The following previously supplied orbit and coverage results are also recorded in the configuration: inclined non-SSO LEO, inclination 75°, reference RAAN 30°, orbital period 93.58 min, 30-day sampled coverage 100%, mean daily coverage 18.80%, mean 48-hour coverage 35.61%, and longest local observation-start gap 325.47 h. These are external results, not outputs of this script, and do not automatically update when the inputs change.


The required usable rows per band are calculated as ceil(ground-track speed / (acquisition frequency * GSD * (1 - overlap))). This is a mission requirement under a simplified along-track model, not a confirmed camera specification. Run `python image_overlap.py` to calculate it from the settings in `config.py`.
