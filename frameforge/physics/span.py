"""Screen-scale approximation for a uniform span rotating about its bank end."""
from math import cos, asin, exp, isfinite

def fall_angle(seconds, length, clearance, *, gravity=9.80665, drag=1.1):
    """Return downward angle in radians. Clearance is the tip's travel to its stop.
    Integrate torque about a fixed end with linear rotational damping.
    The stop is inelastic. No fluid pressure or fracture solver is implied.
    """
    if not all(map(isfinite, (seconds, length, clearance, gravity, drag))) or not (
        length > 0 and 0 <= clearance <= length and gravity > 0 and drag >= 0
    ):
        raise ValueError("invalid span geometry or motion parameters")
    stop = asin(clearance / length)
    angle = velocity = 0.0
    while seconds > 0 and angle < stop:
        dt = min(1 / 240, seconds)
        velocity = (velocity + 1.5 * gravity / length * cos(angle) * dt) * exp(-drag * dt)
        angle += velocity * dt
        seconds -= dt
    return min(stop, angle)
