"""Real things, measured. Every hero prop is compared with its real counterpart before it is filmed.

Add an entry here BEFORE modelling a new object: real dimensions, how it is built, how it moves,
and where the numbers come from. real(name, **measured) then refuses geometry that drifts away.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Real:
    size: dict  # measured quantity: (low, high), metres unless the name says otherwise
    made: str  # construction the model must show
    moves: str  # behaviour the animation must show
    source: str  # where the numbers come from; "estimate" marks anything not looked up


REAL = {
    "wagasa": Real(
        dict(diameter=(1.05, 1.32), length=(0.72, 0.90), ribs=(44, 70), shaft=(0.018, 0.030)),
        "44 to 48 split bamboo ribs under one skin of oiled paper; the same number of short stretcher ribs meet a sliding hub; dark paper cap on the crown; straight cone, never a dome",
        "opens by pushing the lower hub up the shaft; paper folds inward between the ribs; canopy lags the hand and lifts in gusts; water runs along each rib and leaves at the tips",
        "https://www.gltjp.com/en/article/item/21211/ (1.10 m or more, 48 ribs bangasa, 44 janome); length, slope and shaft are estimates",
    ),
    "katana": Real(
        dict(blade=(0.60, 0.80), total=(0.95, 1.12), curve=(0.010, 0.022), width=(0.028, 0.036), guard=(0.070, 0.085)),
        "single edge with a ridge line and pale temper line, collar, guard, wrapped handle with diamond openings",
        "edge leads the cut; draw is edge up from the left hip; about 1.1 to 1.5 kg, so the wrists start it and the body finishes it",
        "https://swordsofnorthshire.com/blogs/theblade/katana-length",
    ),
    "tea_bowl": Real(
        dict(diameter=(0.095, 0.130), height=(0.060, 0.085)),
        "thrown clay with real wall thickness, foot ring, glaze that stops short of the foot",
        "held from below with one hand and steadied with the other; steam rises only while the tea is hot",
        "https://www.hibiki-an.com/sp/product_info.php/products_id/350 (12 x 8 cm); https://museum.wales/collections/online/object/04b56eb7-2ff0-3bfb-973e-634b84dbf489 (10.4 x 7.8 cm)",
    ),
    "paper_lantern": Real(
        dict(diameter=(0.22, 0.34), height=(0.34, 0.60), hoops=(12, 40)),
        "one spiral of split bamboo under paper, black wooden rims top and bottom, open top",
        "hangs from one point and swings as a pendulum; the flame, not the whole skin, is brightest",
        "estimate",
    ),
    "rain": Real(
        dict(drop_mm=(0.5, 5.0), speed=(2.0, 9.5)),
        "separate drops; a camera sees streaks whose length is fall speed times shutter time",
        "2 mm drops fall near 6.5 m/s and 3 mm near 8 m/s; wind tilts every streak the same way; sheltered ground stays free of falling drops",
        "https://glossary.ametsoc.org/wiki/Raindrops ; https://hypertextbook.com/facts/2007/EvanKaplan.shtml ; speed curve: Atlas et al. 1973",
    ),
}


def real(name, **measured):
    """Compare built geometry with the reference. Returns the measurements, raises on any mismatch."""
    if name not in REAL:
        raise KeyError(f"{name}: look the real object up and add it to physics/reference.py first")
    ref = REAL[name].size
    missing = ref.keys() - measured.keys()
    if missing:
        raise ValueError(f"{name}: not measured {sorted(missing)}")
    for key, value in measured.items():
        lo, hi = ref[key]
        if not lo <= value <= hi:
            raise ValueError(f"{name}: {key} is {value:.3f}, the real one is {lo} to {hi}")
    return measured
