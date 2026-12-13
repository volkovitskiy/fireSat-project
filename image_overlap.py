"""Calculate the per-band detector rows needed for along-track overlap."""

import math

import config


def required_rows(speed, frequency, gsd, overlap):
    """Return the minimum whole rows for the desired along-track overlap."""
    if speed <= 0 or frequency <= 0 or gsd <= 0:
        raise ValueError("Speed, frequency and GSD must be positive")
    if not 0 <= overlap < 1:
        raise ValueError("Overlap must be at least 0 and less than 1")
    return math.ceil(speed / (frequency * gsd * (1 - overlap)))


def main():
    gsd = config.ORBIT_ALTITUDE * config.PIXEL_PITCH / config.FOCAL_LENGTH
    rows = required_rows(config.GROUND_TRACK_SPEED, config.ACQUISITION_FREQUENCY_HZ,
                         gsd, config.MINIMUM_IMAGE_OVERLAP)
    print(f"GSD: {gsd:.1f} m")
    print(f"Required overlap: {config.MINIMUM_IMAGE_OVERLAP:.0%}")
    print(f"Required usable rows per band: {rows}")
    print("This is a requirement; the camera's usable rows are not confirmed.")


if __name__ == "__main__":
    main()
