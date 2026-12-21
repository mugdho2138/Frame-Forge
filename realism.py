"""Physical reference helpers. Geometry is Y-up; scale is explicit in meters/unit."""

from math import sqrt, isfinite
import numpy as np

G = 9.80665


def meters(value, meters_per_unit):
    if not isfinite(meters_per_unit) or meters_per_unit <= 0:
        raise ValueError("meters_per_unit must be positive")
    return np.asarray(value, dtype=float) * meters_per_unit


def overhead(
    floor_y, underside_y, head_top_y, meters_per_unit, *, minimum=2.45, margin=0.25
):
    """Design defaults for ordinary street overhangs; marker heights in world units."""
    height, gap = meters(
        [underside_y - floor_y, underside_y - head_top_y], meters_per_unit
    )
    if not np.isfinite([height, gap]).all() or height < minimum or gap < margin:
        raise ValueError(
            f"overhead clearance: {height:.2f} m above floor, {gap:.2f} m above head"
        )


def supported(bottom_y, surface_y, meters_per_unit, *, tolerance=0.025):
    gap = float(meters(bottom_y - surface_y, meters_per_unit))
    if not isfinite(gap) or abs(gap) > tolerance:
        raise ValueError(f"support mismatch {gap:.3f} m")


def size(dimensions, lower_m, upper_m, meters_per_unit):
    extent = meters(dimensions, meters_per_unit)
    lo, hi = np.asarray(lower_m), np.asarray(upper_m)
    if (
        extent.shape != (3,)
        or not np.isfinite(extent).all()
        or np.any(extent <= 0)
        or np.any(extent < lo)
        or np.any(extent > hi)
    ):
        raise ValueError(f"out-of-range dimensions {extent} m")


def fall(origin, velocity, seconds, meters_per_unit=1.0, floor_y=0.0):
    """Position of a dropped point in world units until its first floor impact."""
    meters(0, meters_per_unit)
    p, v = np.asarray(origin, float), np.asarray(velocity, float)
    if (
        p.shape != (3,)
        or v.shape != (3,)
        or not np.isfinite([p, v]).all()
        or p[1] < floor_y
        or seconds < 0
        or not isfinite(seconds)
    ):
        raise ValueError("invalid drop")
    gravity = G / meters_per_unit
    impact = (v[1] + sqrt(v[1] ** 2 + 2 * gravity * (p[1] - floor_y))) / gravity
    t = min(seconds, impact)
    return p + v * t + np.array([0.0, -0.5 * gravity * t * t, 0.0])


def check_markers(markers, contract):
    """Check named, measured markers from the actual animated geometry."""
    scale = contract["meters_per_unit"]
    meters(0, scale)
    for rule in contract.get("checks", []):
        name, kind = rule["name"], rule["kind"]
        if name not in markers:
            raise ValueError("missing physical marker " + name)
        data = markers[name]
        # Explicit inactive markers permit a supported object to enter free fall;
        # the contract must allow that phase. Never silently skip an absent marker.
        if data is None and rule.get("allow_inactive", False):
            continue
        try:
            if kind == "overhead":
                overhead(
                    *data,
                    scale,
                    minimum=rule.get("minimum", 2.45),
                    margin=rule.get("margin", 0.25),
                )
            elif kind == "support":
                supported(*data, scale, tolerance=rule.get("tolerance", 0.025))
            elif kind == "size":
                size(data, rule["lower_m"], rule["upper_m"], scale)
            else:
                raise ValueError("unknown physical check " + kind)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"{name}: {exc}") from exc


def bounds_y(transform, local_size):
    """Exact vertical extrema of a transformed box; includes head rotation."""
    m, d = np.asarray(transform, float), np.asarray(local_size, float)
    if (
        m.shape != (4, 4)
        or d.shape != (3,)
        or not np.isfinite(m).all()
        or not np.isfinite(d).all()
        or np.any(d <= 0)
    ):
        raise ValueError("invalid marker box")
    half = float(np.abs(m[1, :3]) @ (d / 2))
    return float(m[1, 3] - half), float(m[1, 3] + half)


def balloon_net_lift(volume_m3, total_mass_kg, air_density=1.2):
    """Net upward force in N, before aerodynamic drag or string tension."""
    if not all(isfinite(v) and v > 0 for v in (volume_m3, total_mass_kg, air_density)):
        raise ValueError("invalid balloon properties")
    return G * (volume_m3 * air_density - total_mass_kg)
