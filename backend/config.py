# ============================================================
# CONFIGURATION
# ============================================================

# PPE classes considered as safety violations
VIOLATION_CLASSES = {
    "NO-Hardhat",
    "NO-Mask",
    "NO-Safety Vest"
}


# Vehicle / machinery classes
VEHICLE_CLASSES = {
    "vehicle",
    "machinery"
}


# Default collision threshold in pixels
DEFAULT_COLLISION_THRESHOLD = 100


# Restricted zone configuration

CIRCLE_ZONE_CENTER_X = 0.20
CIRCLE_ZONE_CENTER_Y = 0.25

CIRCLE_ZONE_RADIUS = 0.13


RECT_ZONE_X1 = 0.65
RECT_ZONE_Y1 = 0.60

RECT_ZONE_X2 = 0.95
RECT_ZONE_Y2 = 0.90


# Number of events to retain
MAX_EVENT_LOGS = 15