"""Inputs for the mission and the radiometric sensitivity study.

Edit these values before running sensitivity.py. Lengths are in metres unless
otherwise stated, temperatures are in kelvin, and fire areas are in square metres.
"""

# Mission and camera
ORBIT_ALTITUDE = 450_000
PAYLOAD = "INO EXARA"
HORIZONTAL_RESOLUTION = 1024  # pixels
VERTICAL_RESOLUTION = 768  # pixels
PIXEL_PITCH = 14e-6
FOCAL_LENGTH = 75e-3
BIT_DEPTH = 16  # bits per pixel
SPECTRAL_BANDS = 2
FRAMES_PER_ACQUISITION = 1
ACQUISITION_FREQUENCY_HZ = 0.5  # acquisitions per second
MINIMUM_IMAGE_OVERLAP = 0.20  # fraction of each image along track
GROUND_TRACK_SPEED = 7000  # approximate speed in m/s
POINTING_MODE = "Nadir"
OBSERVATION_AREA = "Finland"
SIMULATION_DURATION = 30  # days

# Previously supplied orbit and coverage results (not calculated by this study)
ORBIT_FAMILY = "Inclined non-SSO LEO"
INCLINATION = 75  # degrees
REFERENCE_RAAN = 30  # degrees
ORBITAL_PERIOD = 93.58  # minutes
COVERAGE_30_DAY = 100  # percent
MEAN_DAILY_COVERAGE = 18.80  # percent
MEAN_48_HOUR_COVERAGE = 35.61  # percent
LONGEST_OBSERVATION_GAP = 325.47  # hours

# Radiometric study
WAVELENGTHS = (3.9e-6, 11e-6)  # MWIR and LWIR
FIRE_TEMPERATURES = (500, 600, 800, 1000, 1200)
BACKGROUNDS = (270, 290, 310)
THRESHOLDS = (2, 5, 10, 20)
MIN_FIRE_AREA = 0.001
MAX_FIRE_AREA = 10_000
AREA_SAMPLES = 701
ATMOSPHERIC_TRANSMISSION = 1.0  # assumed; the model has no atmospheric losses
DETECTOR_SENSITIVITY = None  # unknown; detector noise is not modeled
