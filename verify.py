"""Verify the vector repeat. It reads only the adjacent SVG and HTML files.

python -B verify.py --shapes-only       Standard-library structure and placement test
python -B verify.py                     Also compare renders (PyMuPDF and NumPy)

The JSON report goes to standard output. All test mutations exist only in memory.
Made by PaperGrid AI Studio with an AI programming agent.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SVG = "{http://www.w3.org/2000/svg}"
XL = "{http://www.w3.org/1999/xlink}href"
INKS = {
  "garden": [
    "#102f32",
    "#abd2a9",
    "#60a388",
    "#f5e4ad",
    "#dfaa52",
    "#fb6033",
    "#ffc35f"
  ],
  "persimmon": [
    "#f8edd1",
    "#183e38",
    "#27705d",
    "#c94128",
    "#ef7646",
    "#eb5f21",
    "#e8a435"
  ],
  "indigo": [
    "#efecdd",
    "#192d56",
    "#23578c",
    "#3e7579",
    "#749c96",
    "#215080",
    "#bb6334"
  ],
  "damson": [
    "#39233e",
    "#ffb69e",
    "#eb7973",
    "#f1ce96",
    "#e2a450",
    "#ff6450",
    "#ffd28b"
  ]
}
N = 320
LIMIT = 24
HALF_BAND = 8


def require(condition, note):
    if not condition:
        raise ValueError(note)


def vectors(source):
    require("<!DOCTYPE" not in source and "<!ENTITY" not in source, "DTD or entities")
    root = ET.fromstring(source)
    require(root.tag == SVG + 'svg', "Expected SVG")
    elements = list(root.iter())
    ids = {el.get("id"): el for el in elements if "id" in el.attrib}
    require(len(ids) == sum("id" in el.attrib for el in elements), "Duplicate id")
    allowed = {"svg", "title", "desc", "defs", "path", "g", "rect", "use", "clipPath"}
    for el in elements:
        require(el.tag in {SVG + name for name in allowed}, "Unexpected element")
        for name, value in el.attrib.items():
            require(not name.lower().startswith("on") and name != "style", "Active content")
            if "href" in name:
                require(name == XL and value[0] == "#" and value[1:] in ids, "Non-local link")
            if "url(" in value.lower():
                require(name == "clip-path" and value == "url(#trim)" and "trim" in ids, "Unexpected URL")
        if el.tag == SVG + "path":
            require(el.get("fill-rule") == "evenodd", "Cut rule changed")
    return root, ids


def shapes(tile, leaf):
    root, objects = vectors(tile)
    _, leafparts = vectors(leaf)
    require(root.get("viewBox") == "0 0 320 320", "Wrong tile window")
    require((root.get("width"), root.get("height")) == ("320", "320"), "Wrong dimensions")
    require(objects["impressions"].get("clip-path") == "url(#trim)", "Missing trim")
    require(len(objects["impressions"]) == 5, "Expected five printed groups")
    for key in ["wing-a", "wing-b", "stalk"]:
        require(objects[key].get("d") == leafparts[key].get("d"), "Leaf and tile disagree")
    wanted = {
        "corner-a": ("a", 12, 9), "centre-b": ("b", 172, 169),
        "copy-right": ("a", 332, 9), "copy-below": ("a", 12, 329),
        "copy-diagonal": ("a", 332, 329)
    }
    for key, (kind, x, y) in wanted.items():
        node = objects[key]
        require(node in objects["impressions"], "Detached placement")
        require(node.attrib == {"id": key, XL: "#rosette-" + kind, "x": str(x), "y": str(y)},
                "Placement differs at " + key)
    for arm, transform in [("a", "rotate(70) translate(15 -20) scale(0.81)"),
                           ("b", "rotate(40) translate(11 -21) scale(0.64)")]:
        rosette = objects["rosette-" + arm]
        copies = [(e.get(XL), e.get("transform")) for e in rosette if e.tag == SVG + "use"]
        require(copies == [("#spoke-" + arm, "rotate(%d)" % d) for d in (0, 90, 180, 270)],
                "Check quarter turns")
        require(objects["spoke-" + arm][0].get("transform") == transform, "Check inner placement")
    require("PaperGrid AI Studio" in tile and "AI programming agent" in leaf, "Missing credit")
    return {"leaf_paths_shared": 3, "quarter_turns_each": 4, "placements": 5,
            "edge_translation": [N, N], "external_references": 0}


def recolour(source, name):
    colors = dict(zip(INKS['garden'], INKS[name]))
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: colors.get(m.group(), m.group()), source)


def continuous(tile, stock):
    # Place whole shapes on a single 960-square field. Nothing clips its interior.
    # Do not use the placement list in tile.svg as the reference.
    defs = tile.split("<defs>", 1)[1].split("</defs>", 1)[0]
    defs = defs.split("<clipPath", 1)[0]
    document = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="960" height="960" viewBox="0 0 960 960">',
        '<defs>', defs, '</defs>', f'<rect width="960" height="960" fill="{stock}"/>'
    ]
    for kind, x, y, count in [('b', 172, 169, 3), ('a', 12, 9, 4)]:
        for col in range(count):
            for row in range(count):
                document.append(f'<use xlink:href="#rosette-{kind}" x="{x+col*N}" y="{y+row*N}"/>')
    return ''.join(document) + '</svg>'


def mutate(text, case):
    if case == 'clean':
        return text
    if case == 'offset-one':
        original = 'id="copy-diagonal" xlink:href="#rosette-a" x="332"'
        require(text.count(original) == 1, "Control not found")
        return text.replace(original, original[:-4] + '333"')
    edited, count = re.subn('<use id="copy-' + case + '" [^>]+/>', '', text)
    require(count == 1, "Missing control")
    return edited


def pixels(text, scale, mu, np):
    with mu.open(stream=text.encode("utf8"), filetype="svg") as doc:
        page = doc[0]
        pix = page.get_pixmap(matrix=mu.Matrix(scale, scale), colorspace=mu.csRGB, alpha=False)
        return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)


def compare(text, mu, np, colour, scale, cases):
    tile = recolour(text, colour)
    control = pixels(continuous(tile, INKS[colour][0]), scale, mu, np).astype(np.int16)
    axis = np.arange(N * 3 * scale) + .5
    bands = (abs(axis - N * scale) < HALF_BAND * scale) | (abs(axis - 2 * N * scale) < HALF_BAND * scale)
    mask = bands[:, None] | bands[None, :]
    count = int(mask.sum())
    results = {}
    for case in cases:
        sheet = np.tile(pixels(mutate(tile, case), scale, mu, np), (3, 3, 1))
        difference = np.abs(sheet - control).max(axis=2)
        band = difference[mask]
        n = int((band > LIMIT).sum())
        detected = n > count / 1000
        if case == 'clean':
            require(not detected, f"Clean tile failed at {scale}x")
        else:
            require(n > count / 100, f"Control {case} not detected")
        results[case] = {
            "band_samples": count,
            "different_band_pixels": int((band > 0).sum()),
            "band_peak_channel_delta": int(band.max()),
            "flagged_band_pixels": n,
            "flagged_full_sheet_pixels": int((difference > LIMIT).sum()),
            "defect_detected": bool(detected)
        }
    return {"palette": colour, "scale": scale, "sheet_px": 3*N*scale, "tests": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shapes-only", action="store_true")
    args = parser.parse_args()
    tile = (HERE/"tile.svg").read_text(encoding="utf8")
    leaf = (HERE/"leaf.svg").read_text(encoding="utf8")
    report = {"project": "One leaf, on repeat.", "shape_checks": shapes(tile, leaf),
              "tile_sha256_lf": hashlib.sha256(tile.encode("utf8")).hexdigest()}
    if (HERE/"index.html").exists():
        html = (HERE/"index.html").read_text(encoding="utf8")
        require(tile in html and leaf in html, "Embedded artwork differs from source")
        report["embedded_svgs_match"] = True
    if not args.shapes_only:
        import numpy as np
        import pymupdf as mu
        report["renderer"] = f"PyMuPDF {mu.VersionBind}, MuPDF {mu.VersionFitz}"
        report["sampling"] = {
            "unit": "SVG units",
            "seam_centres": [N, 2*N], "band_half_width": HALF_BAND,
            "flag_if_max_abs_rgb_difference_above": LIMIT,
            "flag_if_fraction_in_seam_bands_above": 0.001,
            "control_minimum_detected_fraction": 0.01,
            "note": ("The seam bands are the union of four strips. Intersections count once. "
                     "Antialiasing can vary by renderer. These measurements apply to this artwork.")
        }
        testset = ["clean", "right", "below", "diagonal", "offset-one"]
        report["runs"] = [compare(tile, mu, np, "garden", s, testset) for s in (1, 2, 3)]
        for colour in list(INKS)[1:]:
            report["runs"].append(compare(tile, mu, np, colour, 1, ["clean", "diagonal"]))
    report["result"] = "PASS"
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
