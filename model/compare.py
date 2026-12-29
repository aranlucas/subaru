"""Quantify the visible edges in the five full-size studio views.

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


# Visible bumper silhouette below each lamp. Sample from the white
# background inwards, stopping before the tire or the underbody shadow.
# The intervals are y-min, y-max, starting x and ending x.
CORNERS = {
    ("front-angle", "front corner"): (348, 486, 0, 99),
    ("side", "front corner"): (348, 441, 0, 101),
    ("side", "rear corner"): (327, 424, 1024, 946),
    ("rear-angle", "rear corner"): (310, 436, 0, 97),
    ("front", "front corner"): (361, 545, 1024, 714),
    ("rear", "rear corner"): (310, 490, 1024, 704),
}


@lru_cache(maxsize=10)
def luminance(path):
    with Image.open(path) as src:
        if src.size != (1024, 676):
            raise ValueError(f"{path} is {src.size}, expected a full 1024 × 676 view")
        pixels = np.asarray(src.convert("RGBA"), dtype=float)
    alpha = pixels[:, :, 3] / 255
    return (pixels[:, :, :3] @ [.2126, .7152, .0722]) * alpha + (1 - alpha) * 255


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
    if key in CORNERS:
        start, stop, x, end = CORNERS[key]
        points = np.c_[np.full(stop - start, x), np.arange(start, stop) + .5]
        normals = np.tile([np.sign(end - x), 0], (len(points), 1))
        length = abs(end - x)
        return crossings(image, points, normals, np.linspace(0, length, 5 * length + 1), 248, True)
    level, radius, guide = TRACES[key]
    if photo:
        radius = 9 if key[1].endswith("arch") else 5
    steps = np.linalg.norm(np.diff(guide, axis=0), axis=1)
    stations = np.r_[0, np.cumsum(steps)]
    curve = CubicSpline(stations, guide, bc_type="natural")
    t = np.linspace(0, stations[-1], 241)
    normals = curve(t, 1)[:, ::-1] * [1, -1]
    normals /= np.linalg.norm(normals, axis=1)[:, None]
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


def compare(reference, model):
    results = []
    for view, feature in [*TRACES, *CORNERS]:
        key = (view, feature)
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
    args = parser.parse_args()
    rows = compare(args.reference, args.model)
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print("View          Edge             Used / probes      Mean      P95")
        for row in rows:
            used = f"{row['samples']} / {row['probes']}"
            summary = "insufficient coverage"
            if row["samples"]:
                summary = f"{row['mean_px']:6.2f} px {row['p95_px']:6.2f} px"
            print(f"{row['view']:13} {row['feature']:16} {used:14} {summary}")
    if any(row["samples"] < .7 * row["probes"] for row in rows):
        raise SystemExit("Fewer than 70% of the probes matched on at least one trace. Inspect the overlay.")

