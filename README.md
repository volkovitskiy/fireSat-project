# fireSat-project

This project is a preliminary study of a Finland-focused wildfire observation satellite. It combines a radiometric model of fire and background temperatures, an estimate of imaging opportunities and data generation, and a simulation of downlink through Sodankylä. Mission and camera settings are in [config.py](config.py); the baseline is described in [input parameters](docs/input-parameters.md).

## Results at a glance

For the supplied 30-day orbit and baseline settings:

- The imaging study finds 76 opportunities and 4,974 seconds of imaging using the 2-second ground track. See the [time-step comparison](docs/time-step-comparison.md) and [daily data budget](results/imaging/daily_data_budget.csv).
- The imaging budget generates about 3,912 MB of uncompressed data. The downlink simulation transmits 74.5%, 98.7%, and 99.6% of that data at 0.5, 1, and 2 Mbps, respectively. See the [downlink summary](results/downlink/summary.csv) and [storage plot](results/downlink/storage_over_time.png).
- The radiometric model compares example fire areas and temperatures against illustrative brightness-temperature thresholds. See the [radiometric summary](docs/radiometric-summary.md) and [results](results/sensitivity/).

These are model estimates for the stated inputs, not verified operational or detection performance.

## Setup and running the studies

The existing tests passed with Python 3.13.9. From the project folder, create and activate a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest
```

In VS Code, select the same environment with **Python: Select Interpreter**. Dependency versions are not pinned, so results with other environments may vary.

Run the studies from the project folder:

```text
python sensitivity.py
python imaging_opportunities.py
python data_budget.py
python plot_imaging_verification.py
python plot_daily_budget.py
python downlink_simulation.py
```

The imaging scripts use the supplied `data/selected_orbit_ground_track.csv`. Run them in the order shown: the data budget needs the imaging opportunities, and the downlink simulation needs the imaging data budget. Outputs are saved under `results/`. Run `python footprint.py` and `python image_overlap.py` separately for the footprint and detector-row calculations.

Run the tests with:

```text
python -m pytest -q
```

## Input data and limitations

The supplied ground track and station contact files are results from the companion [orbit propagation project](https://github.com/volkovitskiy/orbit-propagation). They represent the selected 450 km orbit over 30 days; changing orbit settings in this repository does not regenerate them. The [Finland boundary data](data/finland_boundary/README.md) includes its source and coordinate system.

This is a preliminary study. The radiometric model uses idealized blackbodies and does not model atmospheric losses or detector noise. Imaging opportunities are geometric intersections with a simplified Finland boundary, without clouds or a verified operating schedule. The downlink simulation uses simplified contact, preparation, and data-arrival assumptions. The sections below describe these limits in more detail.

## Radiometric sensitivity

Run `python sensitivity.py` to generate graphs and CSV files in `results/sensitivity/`. It checks 701 fire areas from 0.001 to 10,000 m² and uses an estimated pixel area of 7,056 m² (84 m × 84 m at nadir).

Run `python footprint.py` to calculate one observation footprint and its corners relative to the subsatellite point. It models a flat rectangle aligned with the direction of travel; it does not calculate geographic coordinates or account for Earth curvature.

[radiance.py](radiance.py) calculates blackbody radiance, combines fire and background radiance, and converts radiance back to brightness temperature. Wavelengths are in metres, temperatures are in kelvin, and radiance is in W m⁻³ sr⁻¹. Use positive wavelengths, temperatures, and radiance; fire area should be between zero and the pixel area.

Graph 5 shows the first sampled fire area with a brightness-temperature difference greater than each threshold. These thresholds are examples, not proven detection limits. Larger fires do not always pass: when a fire fills the pixel, the two temperatures become equal in this model.

See the [radiometric summary](docs/radiometric-summary.md) for example results and model limitations.

## Imaging opportunities

Run `python imaging_opportunities.py` to check the ground track against the Finland boundary. The input file is `data/selected_orbit_ground_track.csv`; the output folder contains `payload_activity.csv` (one on/off value per timestamp) and `opportunities.csv` (consecutive active intervals). Start times are the first active samples; end times are the first inactive samples. A boundary flag marks an interval cut off by the available data.

The orbit CSV uses UTC, geocentric latitude and east-positive longitude in degrees, and altitude above a spherical Earth. To compare it with the EPSG:3067 boundary, the script projects the radial ground direction onto the GRS80 ellipsoid; this is an approximation between the two Earth models. Camera dimensions use each sample's altitude and the optical settings in `config.py`. The rectangle is centred on the subsatellite point and aligned with the direction estimated from neighbouring samples.

These results show geometric intersection with the simplified 2025 Finland boundary, not cloud-free images or a verified operational schedule. The source boundary excludes maritime areas, but is generalized and can include inland water. A footprint that intersects land can still contain sea or other non-land areas. Two-second sampling limits the timing precision, and a footprint can cross the boundary between samples. The model assumes nadir pointing and does not include camera warm-up, clouds, terrain, or Earth curvature across the footprint.

Run `python plot_imaging_verification.py` to generate a map of an interrupted imaging opportunity with the ground track and selected footprints. The figure is saved as `results/imaging/imaging_verification.png`.

## Imaging data budget

After generating the imaging opportunities, run `python data_budget.py`. It writes `imaging_data_budget.csv` and `daily_data_budget.csv` in `results/imaging/`. Days begin at the first ground-track timestamp; a final partial day uses its actual duration for duty cycle. Intervals crossing a day boundary have their time and frames split between the days, while the opportunity count belongs to its start day.

The estimate uses the full detector frame: width * height * bit depth / 8. It assumes one acquisition at the beginning of each active interval and then acquisitions at the configured frequency until the interval ends. Each acquisition retains the configured number of full frames. Thus the frame count is rounded up for a partial acquisition period; the count equals duration * frequency * frames per acquisition when the duration contains a whole number of periods. The two spectral bands are already part of the full detector frame and are not multiplied again. Data volume is uncompressed decimal MB (1 MB = 1,000,000 bytes), without metadata or storage overhead. The calculated usable-row requirement does not reduce this full-frame estimate.

Run `python plot_daily_budget.py` after the data-budget script to generate the daily imaging-duration and data-generation plots in `results/imaging/`. Together with `imaging_verification.png`, these are the three figures for the imaging study.

Run `python image_overlap.py` to calculate the usable rows per spectral band needed for the configured overlap and acquisition frequency. This is a requirement, not a verified camera capability.

## Downlink simulation

Run `python downlink_simulation.py` after `python data_budget.py`. The simulation uses the imaging budget and station contact windows, starting at the first day in `data/daily_contact_time.csv` and ending 30 days later. Results are written to `results/downlink/`: `summary.csv`, `storage_over_time.png`, and `maximum_storage_vs_rate.png`.

The model uses Sodankylä at 0.5, 1, and 2 Mbps. It merges overlapping station windows into one continuous contact, takes 60 seconds of preparation at the start of each merged contact, and applies 80% efficiency to the nominal rate. Preparation may overlap imaging; transmission pauses during imaging and resumes afterward without another preparation period. Contacts clipped at the beginning of the simulation still require a full preparation period.

Each imaging window adds one batch to storage at the end of the window, using its volume from the existing imaging budget. Storage starts empty, uses decimal MB, and drains oldest batches first; partial batches can be transmitted across contacts. Delivery latency runs from the end of imaging until the entire batch has been transmitted. The average and maximum include completed batches only, so unfinished batches are excluded; transmitted volume includes partial batches. This approximation ignores the gradual accumulation of data during imaging and measures latency from the end of the window rather than each acquisition. No additional processing or protocol overhead beyond the stated efficiency is modeled. Regenerate the imaging budget when camera settings or imaging opportunities change.


The [time-step comparison](docs/time-step-comparison.md) compares the original 2-second track with interpolated 1-second positions.
