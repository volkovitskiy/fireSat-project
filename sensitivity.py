"""Calculate and plot a simple two-band fire sensitivity study."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import config
from footprint import calculate_footprint
from radiance import brightness_temperature, mixed_spectral_radiance

# Approximate nadir footprint using the camera geometry.
GSD, SWATH_WIDTH, FOOTPRINT_LENGTH, FOOTPRINT_AREA, FOOTPRINT_CORNERS = calculate_footprint(
    config.ORBIT_ALTITUDE, config.PIXEL_PITCH, config.FOCAL_LENGTH,
    config.HORIZONTAL_RESOLUTION, config.VERTICAL_RESOLUTION,
)
PIXEL_AREA = GSD ** 2
FIRE_TEMPERATURES = config.FIRE_TEMPERATURES
BACKGROUNDS = config.BACKGROUNDS
THRESHOLDS = config.THRESHOLDS
AREAS = np.geomspace(config.MIN_FIRE_AREA, config.MAX_FIRE_AREA, config.AREA_SAMPLES)
OUTPUT = Path(__file__).parent / "results" / "sensitivity"


def temperatures(area, fire_temperature, background):
    # A fire cannot cover more than the whole pixel.
    covered_area = min(area, PIXEL_AREA)
    results = []
    for wavelength in config.WAVELENGTHS:
        radiance = mixed_spectral_radiance(
            wavelength, fire_temperature, background, covered_area, PIXEL_AREA
        )
        results.append(brightness_temperature(wavelength, radiance))
    return results


def calculate_data():
    # Keep one set of results for each background and fire temperature.
    data = {}
    for background in BACKGROUNDS:
        for fire in FIRE_TEMPERATURES:
            values = []
            for area in AREAS:
                values.append(temperatures(area, fire, background))
            data[background, fire] = values
    return data


def save_data(data):
    with (OUTPUT / "sensitivity.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "fire_temperature_K",
                "fire_area_m2",
                "background_temperature_K",
                "threshold_K",
                "mwir_brightness_K",
                "lwir_brightness_K",
                "difference_K",
                "detected",
            ]
        )
        for background in BACKGROUNDS:
            for fire in FIRE_TEMPERATURES:
                for area, (mwir, lwir) in zip(AREAS, data[background, fire]):
                    for threshold in THRESHOLDS:
                        writer.writerow(
                            [
                                fire,
                                area,
                                background,
                                threshold,
                                mwir,
                                lwir,
                                mwir - lwir,
                                mwir - lwir > threshold,
                            ]
                        )


def plot_temperatures(data):
    labels = [
        "MWIR brightness temperature (K)",
        "LWIR brightness temperature (K)",
        "MWIR - LWIR brightness temperature (K)",
    ]
    for number in (2, 3, 4):
        fig, axes = plt.subplots(
            1, 3, figsize=(14, 4), sharey=True, constrained_layout=True
        )
        for ax, background in zip(axes, BACKGROUNDS):
            for fire in FIRE_TEMPERATURES:
                values = data[background, fire]
                if number == 2:
                    y = [mwir for mwir, lwir in values]
                elif number == 3:
                    y = [lwir for mwir, lwir in values]
                else:
                    y = [mwir - lwir for mwir, lwir in values]
                ax.semilogx(AREAS, y, label=f"{fire} K")
            ax.set(title=f"Background {background} K", xlabel="Fire area (m²)")
            ax.grid(True, which="both", alpha=0.3)
        axes[0].set_ylabel(labels[number - 2])
        axes[-1].legend(title="Fire temperature")
        fig.savefig(OUTPUT / f"graph{number}.png", dpi=160)
        plt.close(fig)


def minimum_area(values, threshold):
    # Return the first sampled area that passes the threshold.
    for area, (mwir, lwir) in zip(AREAS, values):
        if mwir - lwir > threshold:
            return area
    return None


def plot_minimum_areas(data):
    fig, axes = plt.subplots(
        1, 3, figsize=(14, 4), sharey=True, constrained_layout=True
    )
    with (OUTPUT / "minimum_detectable_area.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "background_temperature_K",
                "threshold_K",
                "fire_temperature_K",
                "minimum_sampled_area_m2",
            ]
        )
        for ax, background in zip(axes, BACKGROUNDS):
            for threshold in THRESHOLDS:
                minima = []
                for fire in FIRE_TEMPERATURES:
                    minimum = minimum_area(data[background, fire], threshold)
                    minima.append(minimum if minimum is not None else float("nan"))
                    writer.writerow(
                        [
                            background,
                            threshold,
                            fire,
                            minimum if minimum is not None else "",
                        ]
                    )
                ax.semilogy(
                    FIRE_TEMPERATURES, minima, marker="o", label=f"{threshold} K"
                )
            ax.set(title=f"Background {background} K", xlabel="Fire temperature (K)")
            ax.grid(True, which="both", alpha=0.3)
        axes[0].set_ylabel("Minimum sampled fire area exceeding threshold (m²)")
        axes[-1].legend(title="Threshold")
    fig.savefig(OUTPUT / "graph5.png", dpi=160)
    plt.close(fig)


def main():
    OUTPUT.mkdir(exist_ok=True)
    data = calculate_data()
    save_data(data)
    plot_temperatures(data)
    plot_minimum_areas(data)
    print(f"GSD: {GSD:.1f} m; swath: {SWATH_WIDTH / 1000:.2f} km; "
          f"footprint length: {FOOTPRINT_LENGTH / 1000:.2f} km")
    print(f"Pixel area: {PIXEL_AREA:.1f} m^2; results: {OUTPUT}")


if __name__ == "__main__":
    main()
