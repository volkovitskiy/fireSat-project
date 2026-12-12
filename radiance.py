"""Simple blackbody radiance calculations for the fire study."""

import math

from scipy.constants import h, c, k


def spectral_radiance(wavelength, temperature):
    """Calculate radiance using wavelength in metres and temperature in K."""
    exponent = h * c / (wavelength * k * temperature)
    return (2 * h * c**2) / (wavelength**5 * (math.exp(exponent) - 1))


def pixel_filling_factor(fire_area, pixel_area):
    """Calculate what fraction of a pixel is covered by fire."""
    return fire_area / pixel_area


def mixed_spectral_radiance(
    wavelength, fire_temperature, background_temperature, fire_area, pixel_area
):
    """Calculate the radiance from a pixel containing fire and background."""
    fraction = pixel_filling_factor(fire_area, pixel_area)
    fire = spectral_radiance(wavelength, fire_temperature)
    background = spectral_radiance(wavelength, background_temperature)
    return fraction * fire + (1 - fraction) * background


def brightness_temperature(wavelength, radiance):
    """Calculate temperature in K from radiance and wavelength in metres."""
    return (
        h
        * c
        / (wavelength * k * math.log(1 + 2 * h * c**2 / (wavelength**5 * radiance)))
    )
