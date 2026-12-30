"""Measure visible edges in full-size exterior and interior studio views.

Run outside Blender with two folders of local PNGs. No view registration,
rescaling, downloading or file changes happen during a comparison.
"""

from argparse import ArgumentParser
from functools import lru_cache
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates


# Approximate landmarks in the Cars.com frames. They only set the search
# direction and limits. Measure the actual transition in BOTH input images.
# Each key gives the orientation and edge, each value the luminance
# threshold, search radius (px) and guide in [x, y] coordinates.
TRACES = {
    ("side", "front arch"): (112, 36, [
        (109, 438), (112, 415), (120, 389), (136, 367), (160, 351), (187, 343), (215, 340),
        (239, 340), (263, 345), (282, 355), (299, 372), (311, 396), (318, 421), (321, 437),
    ]),
    ("side", "rear arch"): (112, 36, [
        (695, 423), (701, 396), (710, 373), (724, 357), (747, 343), (769, 336), (797, 332),
        (824, 333), (849, 338), (869, 350), (885, 369), (896, 388), (902, 406),
    ]),
    ("front-angle", "front arch"): (112, 36, [
        (531, 481), (539, 429), (550, 384), (564, 355), (581, 335), (600, 323), (622, 318),
        (644, 319), (659, 327), (671, 343), (681, 367), (685, 408), (686, 448),
    ]),
    ("front-angle", "rear arch"): (112, 36, [
        (893, 401), (903, 342), (914, 310), (927, 291), (939, 285), (952, 284), (965, 291),
        (974, 307), (980, 331), (982, 357),
    ]),
    ("rear-angle", "rear arch"): (112, 36, [
        (523, 452), (534, 405), (544, 371), (562, 346), (583, 334), (606, 332), (627, 336),
        (644, 348), (658, 370), (667, 398), (670, 442),
    ]),
    ("rear-angle", "front arch"): (112, 36, [
        (886, 432), (898, 362), (908, 336), (925, 318), (943, 314), (959, 318), (972, 332),
        (980, 357), (983, 398), (983, 419),
    ]),
    ("front", "front apron"): (103, 18, [
        (587, 459), (623, 459), (655, 453), (687, 454), (711, 457), (723, 469), (743, 509),
        (757, 530),
    ]),
    ("front-angle", "front apron"): (110, 21, [
        (238, 420), (273, 420), (286, 417), (323, 417), (345, 425), (378, 481), (388, 496),
    ]),
    ("rear", "rear valance"): (117, 24, [
        (730, 424), (745, 428), (756, 441), (768, 453), (785, 457), (814, 461),
    ]),
    ("rear-angle", "rear valance"): (110, 25, [
        (354, 416), (369, 419), (383, 433), (400, 445), (457, 450), (514, 455),
    ]),
    ("rear", "bumper step"): (127, 18, [
        (296, 402), (535, 403), (726, 405),
    ]),
    ("rear-angle", "bumper step"): (122, 23, [
        (59, 388), (192, 392), (349, 399),
    ]),
    ("front", "fog bezel"): (114, 15, [
        (741, 450), (748, 440), (774, 434), (805, 428), (815, 431), (817, 454), (814, 493),
        (806, 516), (790, 520), (775, 520), (759, 501), (749, 475), (741, 450),
    ]),
    ("front-angle", "fog bezel"): (117, 22, [
        (372, 421), (382, 410), (406, 407), (448, 402), (461, 404), (471, 427), (480, 462),
        (470, 484), (444, 488), (416, 485), (392, 461), (372, 421),
    ]),
    ("front", "windshield"): (137, 18, [
        (283, 235), (302, 193), (327, 150), (349, 122), (376, 119), (510, 118), (646, 119),
        (675, 122), (696, 151), (720, 190), (741, 235), (702, 237), (601, 242), (510, 246),
        (404, 244), (305, 238), (283, 235),
    ]),
    ("front-angle", "windshield"): (142, 29, [
        (261, 218), (310, 174), (371, 128), (397, 109), (466, 101), (585, 99), (678, 101),
        (672, 115), (653, 164), (632, 211), (609, 220), (520, 227), (420, 226), (308, 226),
        (261, 218),
    ]),
    ("front", "headlight"): (147, 13, [
        (699, 336), (712, 321), (736, 312), (764, 302), (788, 291), (795, 280), (805, 293),
        (811, 320), (813, 344), (805, 356), (776, 364), (763, 365), (753, 361), (731, 367),
        (702, 369), (703, 356), (709, 337),
    ]),
    ("front-angle", "headlight"): (151, 19, [
        (351, 312), (368, 300), (399, 293), (452, 280), (512, 263), (533, 259), (538, 263),
        (530, 287), (513, 314), (491, 330), (442, 343), (419, 344), (407, 340), (385, 342),
        (353, 344), (361, 316),
    ]),
    ("rear", "rear window"): (134, 20, [
        (274, 201), (294, 153), (319, 101), (333, 88), (375, 82), (512, 80), (642, 82),
        (695, 87), (714, 119), (735, 170), (748, 201), (684, 215), (584, 221), (512, 222),
        (435, 222), (342, 216), (274, 201),
    ]),
    ("rear-angle", "rear window"): (140, 21, [
        (79, 215), (107, 174), (144, 129), (166, 112), (243, 107), (353, 108), (405, 111),
        (420, 117), (419, 150), (408, 216), (358, 229), (306, 233), (217, 234), (140, 230),
        (79, 215),
    ]),
    ("side", "tail lamp"): (138, 18, [
        (909, 267), (912, 262), (921, 259), (945, 257), (960, 257), (973, 262), (981, 273),
        (985, 290), (983, 305), (978, 309), (968, 309), (957, 308), (942, 296), (921, 278),
        (909, 267),
    ]),
    ("rear", "tail lamp"): (138, 20, [
        (689, 268), (733, 259), (764, 252), (766, 244), (753, 238), (720, 234), (734, 226),
        (779, 216), (794, 214), (806, 220), (809, 238), (811, 272), (814, 294), (810, 305),
        (785, 305), (749, 301), (718, 293), (700, 279), (689, 268),
    ]),
    ("rear-angle", "tail lamp"): (141, 22, [
        (326, 276), (394, 262), (397, 252), (390, 247), (360, 245), (368, 238), (427, 228),
        (468, 228), (492, 236), (493, 247), (478, 277), (462, 305), (422, 308), (385, 305),
        (353, 300), (326, 276),
    ]),
}


# A bright window is an especially useful datum in a dark cabin.
# Opposite edges run in opposite directions so all the normals still
# point from the dark surface towards the lighter one. Do not follow
# through a head restraint, mirror, binnacle or other obstruction.
INTERIOR = {
    ("dashboard", "screen base"): (201, 31, [
        (282, 281), (319, 281), (395, 279), (470, 278), (545, 277),
        (621, 281), (696, 283), (734, 284),
    ]),
    ("dashboard", "mirror"): (224, 24, [
        (571, 182), (536, 184), (501, 184), (466, 182), (449, 181),
    ]),
    ("dashboard", "left visor"): (193, 28, [
        (353, 96), (316, 96), (279, 99), (242, 100), (205, 102), (187, 102),
    ]),
    ("dashboard", "driver cushion"): (119, 40, [
        (390, 571), (342, 568), (294, 566), (270, 566), (246, 567), (222, 576), (198, 592),
    ]),
    ("dashboard", "right cushion"): (119, 40, [
        (798, 581), (774, 570), (703, 567), (656, 568), (632, 570), (609, 588),
    ]),
    ("driver", "wheel rim"): (119, 17, [
        (546, 137), (508, 124), (464, 117), (443, 116), (421, 118), (399, 121), (377, 126),
    ]),
    ("driver", "screen base"): (192, 31, [
        (339, 62), (424, 60), (509, 57), (594, 56), (679, 55), (764, 56),
    ]),
    ("center-stack", "radio display"): (61, 27, [
        (615, 196), (559, 194), (512, 194), (470, 196), (421, 196),
    ]),
    ("front-seats", "window sill"): (191, 39, [
        (294, 150), (352, 149), (436, 148), (494, 147), (553, 147),
    ]),
    ("passenger-dash", "screen base"): (182, 46, [
        (555, 132), (599, 133), (644, 135), (689, 138), (734, 141),
        (779, 145), (824, 148), (869, 151), (914, 153),
    ]),
    ("rear-seats", "window sill"): (202, 62, [
        (46, 118), (119, 116), (206, 114), (249, 113), (292, 111),
    ]),
    ("armrest", "lid insert"): (106, 63, [
        (622, 227), (623, 255), (623, 283), (624, 311), (624, 325),
    ]),
    ("engine-bay", "cover ribs"): (97, 28, [
        (563, 374), (525, 375), (485, 375), (445, 374), (403, 372),
    ]),
    # Start below the strut feet and stop before the lamp caps.
    # Follow the white paint where it meets the outside of the seal.
    ("cargo", "left seal"): (131, 24, [
        (159, 260), (167, 240), (175, 220), (185, 200), (194, 180), (199, 170),
    ]),
    ("cargo", "right seal"): (131, 24, [
        (827, 170), (832, 180), (842, 200), (851, 220), (860, 240), (868, 260),
    ]),
    ("cargo", "load lip"): (134, 22, [
        (775, 553), (707, 559), (640, 562), (573, 564), (506, 564),
        (439, 564), (372, 562), (305, 559), (238, 553),
    ]),
}


# Visible bumper silhouette below each lamp. Sample from the white
# background inwards, stopping before the tire or the underbody shadow.
# The intervals are y-min, y-max, starting x and ending x.
CORNERS = {
    ("front-angle", "front corner"): (348, 486, 0, 99),
    ("front-passenger", "front corner"): (358, 494, 1024, 923),
    ("side", "front corner"): (348, 441, 0, 101),
    ("side", "rear corner"): (327, 424, 1024, 946),
    ("rear-angle", "rear corner"): (310, 436, 0, 97),
    ("front", "front corner"): (361, 545, 1024, 714),
    ("rear", "rear corner"): (310, 490, 1024, 704),
}

# These three contours sit close together in the far corner of the
# front three-quarter photo. Use the direction of the change in
# brightness to distinguish the two sides of the white painted strip.
# Each row gives y limits, x limits, threshold and bright-to-dark flag.
FRONT_DETAIL = {
    ("front-angle", "far bezel"): (399, 459, 41, 79, 120, False),
    ("front-angle", "far apron"): (411, 463, 41, 95, 120, True),
    ("front-angle", "far tire"): (505, 549, 83, 206, 115, True),
}


# Look from the middle of the windscreen towards each post. Horizontal
# probes stay below the visors and above the parked wipers.
PILLARS = {
    ("dashboard", "left A-pillar"): (122, 262, 312, 120),
    ("dashboard", "right A-pillar"): (122, 262, 710, 904),
}


@lru_cache(maxsize=10)
def luminance(path):
    with Image.open(path) as src:
        if src.size != (1024, 676):
            raise ValueError(f"{path} is {src.size}, expected a full 1024 × 676 view")
        pixels = np.asarray(src.convert("RGBA"), dtype=float)
    alpha = pixels[:, :, 3] / 255
    return (pixels[:, :, :3] @ [.2126, .7152, .0722]) * alpha + (1 - alpha) * 255


# Thin panel gaps have two edges. Probe the center of the dark line,
# perpendicular to the guide, so stroke weight does not bias the fit.
JOINTS = {
    ("front-angle", "hood seam"): [
        (545, 259), (567, 254), (586, 249), (593, 245), (597, 236), (599, 225),
    ],
    ("side", "hood seam"): [(155, 299), (179, 296), (210, 292), (219, 289), (231, 282)],
    ("front-passenger", "hood seam"): [
        (461, 263), (439, 257.5), (422, 253), (417, 248), (414, 237), (413, 228),
    ],
    ("passenger", "hood seam"): [(863, 293), (835, 290), (807, 287), (797, 284), (787, 277)],
    ("front-angle", "bumper seam"): [(527, 317), (538, 329), (547, 341), (556, 354)],
    ("side", "bumper seam"): [(113, 339), (123, 350), (130, 357)],
    ("front-passenger", "bumper seam"): [(476, 325), (466, 337), (458, 349), (453, 358)],
    ("passenger", "bumper seam"): [(910, 329), (899, 340), (887, 353)],
}


def gap_center(image, points, normals):
    # Require contrast on both sides of the trough. An isolated edge,
    # such as a lamp or wheel outline, cannot count as a panel gap.
    offsets = np.linspace(-14, 14, 113)
    rays = points[:, None] + normals[:, None] * offsets[None, :, None]
    samples = map_coordinates(image, np.moveaxis(rays[..., ::-1] - .5, -1, 0), order=1)
    width = 12  # three pixels at quarter-pixel intervals
    core = samples[:, width:-width]
    contrast = np.minimum(samples[:, 2 * width:], samples[:, :-2 * width]) - core
    score = contrast / (1 + (offsets[width:-width] / 4) ** 2)
    peak = np.argmax(score, axis=1)
    rows = np.arange(len(points))
    # Interpolate the center of the stroke after removing the local slope.
    section = samples[rows[:, None], peak[:, None] + np.arange(2 * width + 1)]
    delta = offsets[:2 * width + 1] - offsets[width]
    base = np.linspace(section[:, 0], section[:, -1], len(delta)).T
    mass = np.maximum(base - section - 2, 0)
    shift = offsets[peak + width] + mass @ delta / np.maximum(1, mass.sum(axis=1))
    shift[contrast[rows, peak] < 8] = np.nan
    return points + normals * shift[:, None]


def crossings(image, points, normals, offsets, threshold, from_white=False):
    """Find subpixel crossings without counting a missed sample as a match."""
    rays = points[:, None, :] + normals[:, None, :] * offsets[None, :, None]
    yx = np.moveaxis(rays[..., ::-1] - .5, -1, 0)
    samples = map_coordinates(image, yx, order=1, mode="nearest")
    samples = (samples - threshold) * (-1 if from_white else 1)
    valid = (samples[:, :-1] < 0) & (samples[:, 1:] >= 0)
    # Choose the crossing closest to the local guide. For silhouette
    # samples offsets start at zero, so this picks the outermost edge.
    cost = np.abs((offsets[:-1] + offsets[1:]) / 2)
    j = np.argmin(np.where(valid, cost, np.inf), axis=1)
    rows = np.arange(len(points))
    left, right = samples[rows, j], samples[rows, j + 1]
    t = -left / np.maximum(right - left, 1e-7)
    distance = offsets[j] + t * (offsets[j + 1] - offsets[j])
    distance[~valid.any(axis=1)] = np.nan
    return points + normals * distance[:, None]


def measure(folder, key, photo=False):
    image = luminance(folder / (key[0] + ".png"))
    if key in CORNERS or key in PILLARS or key in FRONT_DETAIL:
        if key in FRONT_DETAIL:
            start, stop, x, end, level, descending = FRONT_DETAIL[key]
        else:
            start, stop, x, end = PILLARS[key] if key in PILLARS else CORNERS[key]
            level, descending = (227 if key in PILLARS else 248), True
        points = np.c_[np.full(stop - start, x), np.arange(start, stop) + .5]
        normals = np.tile([np.sign(end - x), 0], (len(points), 1))
        length = abs(end - x)
        return crossings(image, points, normals, np.linspace(0, length, 5 * length + 1), level, descending)
    if key in JOINTS:
        guide = JOINTS[key]
    else:
        level, radius, guide = INTERIOR[key] if key in INTERIOR else TRACES[key]
        if photo:
            radius = 9 if key[1].endswith("arch") else 5
    steps = np.linalg.norm(np.diff(guide, axis=0), axis=1)
    stations = np.r_[0, np.cumsum(steps)]
    curve = CubicSpline(stations, guide, bc_type="natural")
    count = round(stations[-1]) + 1 if key in JOINTS else 241
    t = np.linspace(0, stations[-1], count)
    normals = curve(t, 1)[:, ::-1] * [1, -1]
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    if key in JOINTS:
        return gap_center(image, curve(t), normals)
    if key in INTERIOR and key[1] in ("window sill", "screen base"):
        # Start in the bright glass and follow it down to the first
        # dark edge. A painted door hem or highlight on the dash can
        # create a second crossing closer to the photographic guide.
        return crossings(image, curve(t) + radius * normals, -normals,
                         np.linspace(0, 2 * radius, 14 * radius + 1), level, True)
    return crossings(image, curve(t), normals, np.linspace(-radius, radius, 14 * radius + 1), level)


def distances(photo, render):
    """Distance from each visible reference point to the closest model edge.

    Require a detected model transition on the same probe. Preserve holes
    in the contour rather than joining the ends across an occluded section.
    """
    visible = np.isfinite(render).all(axis=1)
    segments = visible[1:] & visible[:-1]
    usable = np.isfinite(photo).all(axis=1) & (np.r_[segments, False] | np.r_[False, segments])
    if not usable.any():
        return np.array([])
    offsets = photo[usable, None] - render[:-1][segments]
    vectors = np.diff(render, axis=0)[segments]
    numer = np.sum(offsets * vectors, axis=2)
    denom = np.maximum(1e-8, np.sum(vectors ** 2, axis=1))
    t = np.clip(numer / denom, 0, 1)
    return np.min(np.linalg.norm(offsets - vectors * t[..., None], axis=2), axis=1)


def compare(reference, model, interior=False):
    results = []
    probes = [*INTERIOR, *PILLARS] if interior else [*TRACES, *CORNERS, *FRONT_DETAIL, *JOINTS]
    for key in probes:
        view, feature = key
        photo = measure(reference, key, photo=True)
        errors = distances(photo, measure(model, key))
        results.append(dict(
            view=view, feature=feature, samples=len(errors), probes=len(photo),
            mean_px=round(float(np.mean(errors)), 3) if errors.size else None,
            p95_px=round(float(np.percentile(errors, 95)), 3) if errors.size else None,
        ))
    return results


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True, help="Original gallery PNG directory")
    parser.add_argument("--model", type=Path, required=True, help="Viewer screenshot directory")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--interior", action="store_true", help="Measure the cabin, cargo area and engine bay")
    args = parser.parse_args()
    rows = compare(args.reference, args.model, args.interior)
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print("View             Edge             Used / probes      Mean      P95")
        for row in rows:
            used = f"{row['samples']} / {row['probes']}"
            summary = "insufficient coverage"
            if row["samples"]:
                summary = f"{row['mean_px']:6.2f} px {row['p95_px']:6.2f} px"
            print(f"{row['view']:16} {row['feature']:16} {used:14} {summary}")
    if any(row["samples"] < .7 * row["probes"] for row in rows):
        raise SystemExit("Fewer than 70% of the probes matched on at least one trace. Inspect the overlay.")
