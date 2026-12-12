# fireSat-project

This project uses a simple blackbody model to study how fire area and temperature affect satellite measurements. The starting values are in [input parameters](input-parameters.md).

Install the dependencies with `python -m pip install -r requirements.txt`, then run `python sensitivity.py` to generate graphs and CSV files in `sensitivity_results/`. In VS Code, select the same Python environment with **Python: Select Interpreter**. It checks 701 fire areas from 0.001 to 10,000 m² and uses an estimated pixel area of 7,056 m² (84 m × 84 m at nadir).

[radiance.py](radiance.py) calculates blackbody radiance, combines fire and background radiance, and converts radiance back to brightness temperature. Wavelengths are in metres, temperatures are in kelvin, and radiance is in W m⁻³ sr⁻¹. Use positive wavelengths, temperatures, and radiance; fire area should be between zero and the pixel area.

Graph 5 shows the first sampled fire area with a brightness-temperature difference greater than each threshold. These thresholds are examples, not proven detection limits. Larger fires do not always pass: when a fire fills the pixel, the two temperatures become equal in this model.

See the [radiometric summary](radiometric-summary.md) for example results and model limitations.



