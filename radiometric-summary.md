# Radiometric sensitivity summary

For a background temperature of 290 K, the first sampled fire area above each example threshold is:

| Fire temperature | 5 K threshold | 10 K threshold |
| --- | ---: | ---: |
| 500 K | 9.120 m² | 20.417 m² |
| 600 K | 2.512 m² | 5.623 m² |
| 800 K | 0.525 m² | 1.148 m² |
| 1000 K | 0.204 m² | 0.447 m² |
| 1200 K | 0.107 m² | 0.234 m² |

These are sampled values, not exact detection limits. A fire passes when its MWIR brightness temperature minus its LWIR brightness temperature is greater than the threshold. The thresholds are examples and have not been validated for an actual detector.

The model assumes blackbody surfaces, perfect optics, no atmospheric losses, and a pixel viewed directly below the satellite. It uses one wavelength for each band and does not include detector noise, saturation, clouds, or optical blur. Fires larger than a pixel are treated as filling it completely. At full coverage, both temperatures equal the fire temperature, so their difference is zero and a positive threshold is not passed.

