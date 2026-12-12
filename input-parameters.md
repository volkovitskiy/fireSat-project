# Input parameters

## Orbit and coverage

| Parameter | Value |
| --- | --- |
| Orbit family | Inclined non-SSO LEO |
| Altitude | 450 km |
| Inclination | 75° |
| Reference RAAN | 30° |
| Orbital period | 93.58 min |
| Camera swath | 86.04 km |
| Nadir GSD | 84 m |
| 30-day sampled coverage | 100% |
| Mean daily coverage | 18.80% |
| Mean 48-hour coverage | 35.61% |
| Longest local observation-start gap | 325.47 h |

## Radiometric study

| Parameter | Value | Status |
| --- | --- | --- |
| Detector resolution | 1024 × 768 pixels | HDISCC specification |
| Pixel pitch | 14 µm | HDISCC specification |
| Focal length | 75 mm | Assumed |
| MWIR central wavelength | 3.9 µm | Assumed |
| LWIR central wavelength | 11 µm | Assumed |
| Background temperature | 290 K | Assumed |
| Fire temperature | 500–1200 K | Study range |
| Active fire area | 0.001–10,000 m² | Study range |
| Atmospheric transmission | 1.0 | Initial simplification |
| Detector sensitivity | TBD | Unknown |

The radiometric calculation uses the altitude, pixel pitch and focal length to estimate the nadir GSD as 84 m. The orbit and coverage values above are supplied inputs; the radiometric script does not calculate coverage.
