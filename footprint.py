"""Approximate a single nadir camera footprint on a flat ground plane."""

import config


def calculate_footprint(altitude, pixel_pitch, focal_length, horizontal_pixels, vertical_pixels):
    """Return GSD, width, length, area and rectangle corners in metres.

    Corners are (across-track, along-track) offsets from the subsatellite
    point. Positive along-track is the direction of travel.
    """
    gsd = altitude * pixel_pitch / focal_length
    width = horizontal_pixels * gsd
    length = vertical_pixels * gsd
    area = width * length
    corners = [
        (-width / 2, -length / 2),
        (width / 2, -length / 2),
        (width / 2, length / 2),
        (-width / 2, length / 2),
    ]
    return gsd, width, length, area, corners


def main():
    gsd, width, length, area, corners = calculate_footprint(
        config.ORBIT_ALTITUDE, config.PIXEL_PITCH, config.FOCAL_LENGTH,
        config.HORIZONTAL_RESOLUTION, config.VERTICAL_RESOLUTION,
    )
    print(f"GSD: {gsd:.2f} m")
    print(f"Across-track width: {width / 1000:.2f} km")
    print(f"Along-track length: {length / 1000:.2f} km")
    print(f"Footprint area: {area / 1_000_000:,.2f} km^2")
    print("Corners (across-track, along-track), in metres from the subsatellite point:")
    for across, along in corners:
        print(f"  ({across:.1f}, {along:.1f})")


if __name__ == "__main__":
    main()
