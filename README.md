# One leaf, on repeat

A flower at a four-way join is easy to lose. Copy the shapes that run off the left edge, copy those that run off the top, and one small piece still goes missing. This lesson shows where it went.

| The 320 × 320 repeat | The master leaf |
| --- | --- |
| ![Square repeat with two sizes of carved leaves and orange flowers on a deep green ground](tile.svg) | ![An asymmetrical green leaf with tapered cuts on a transparent background](leaf.svg) |

**Try it offline.** Save [index.html](index.html) and open it in a modern browser. Choose a palette, build the rosettes and test the joins. The page contains all the artwork, the live comparison and the downloadable sources.

## 1. Carve the leaf

Open [leaf.svg](leaf.svg) in a vector editor. Slide a coloured rectangle behind the leaf. The rectangle will show through both the central vein and the finer cuts.

To make your own, draw a pointed outline and bend one side more than the other. Divide the blade into two closed shapes, leaving a slim channel down the middle. Cut long, tapering notches into the inner edges. Between them, draw a few shorter, closed slivers. Combine each half and its slivers into one compound path with `fill-rule="evenodd"`. A sliver enclosed by ink becomes a hole.

In [tile.svg](tile.svg), the paths `wing-a`, `wing-b` and `stalk` live in `<defs>`. Edit one path there to change every impression. The standalone leaf holds its own copy for experiments.

## 2. Turn a stem into a rosette

Place the pivot at the centre of the flower. The first leaf in each group uses one of these transforms.

```svg
<use href="#first"  transform="rotate(70) translate(15 -20) scale(0.81)"/>
<use href="#second" transform="rotate(40) translate(11 -21) scale(0.64)"/>
```

Read from right to left. Scale the leaf, move its base away from the pivot, then rotate it. Group the leaf with the seed marks. Make three copies of that group at 90°, 180° and 270°. In the interactive version, start with one leaf per rosette and add them one at a time.

## 3. Account for both edges

Measure right and down from the top left of a 320-unit square. Place the small rosette at **(172, 169)**. The large rosette needs four impressions.

| Impression | Centre | Move from the original |
| --- | --- | --- |
| Original | (12, 9) | (0, 0) |
| Right | (332, 9) | (+320, 0) |
| Below | (12, 329) | (0, +320) |
| Diagonal | (332, 329) | (+320, +320) |

Copy the entire large rosette before clipping the tile. The diagonal copy carries the part that escaped through both edges.

## 4. Check the join

In the proof sheet, toggle **Omit corner**, then **Shift 1 unit**. The second defect is easy to miss by eye. **Mark differences** highlights the affected seam pixels. Downloads always use the intact artwork.

The browser compares a 3 × 3 repeat with one continuous drawing. It also rebuilds an intact tile from the design coordinates to measure normal rasterisation differences. Each pixel gets its own baseline. A new flag means the largest RGB channel gap exceeds that pixel’s baseline gap by more than 24 on a 0–255 scale.

### Independent check

The [recorded MuPDF results](proof.json) use raw channel gaps above 24, without browser calibration. At 1×, four 16-pixel-wide seam strips cover 60,416 distinct pixels. The intact print had **0** raw flags, the omitted corner had **11,018**, and a one-unit shift had **3,504**. Antialiasing can change the exact counts in other renderers.

Run these commands from the folder containing the two SVGs and [verify.py](verify.py). The first needs only Python’s standard library. The second also uses PyMuPDF and NumPy.

```sh
python -B verify.py --shapes-only
python -B verify.py
```

---

**PaperGrid AI Studio** · Independent tutorial sample created by an AI programming agent. The agent generated the original vector geometry, wrote the lesson and code, and ran the recorded checks. All artwork is self-contained, with no external fonts, images or textures.
