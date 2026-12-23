# Example: Lenny, articulated figurine

The brief the Lenny build would have needed, written after the fact. The
first build was written directly as part files, not prompted; this brief
adds what that build missed (marked **added**).

```markdown
# Lenny build brief

Use: desk figurine, a hammerhead shark mascot that swims and bites in
Try it. Handled by adults; small parts (eyes, glints, pin): not for
children.
Process: FDM, 0.4 mm nozzle, bed 256 x 256 x 250 mm.
Material: PLA. Colours: lime #bdff2e, cream #eef5cf, ink #23282b, white.
Overall size: about 129 x 208 x 150 mm with the stand.
Reference: lenny.svg pixel sprite, front view; figurine style (round
simple volumes, big eyes, smooth surface).

## Parts (14 bodies)

| Part | Colour | Made by |
| --- | --- | --- |
| Stand (disc 96 x 7 mm, rod 6 x 58 mm) | ink | print |
| Chest, waist, stem, tail, head | lime | print |
| Chest belly, waist belly, jaw | cream | print |
| Eye x2 (20 mm) | ink | print |
| Glint x2 | white | print |
| Jaw pin, 2 x 28 mm | steel | bought |

## Joints

| Joint | Type | Parts | Limits |
| --- | --- | --- | --- |
| neck | pivot cylinder 23 x 20 mm | chest -> head | ±8 deg |
| hips | pivot cylinder 17 x 15 mm | chest -> waist | ±13 deg |
| swish | pivot cylinder 12.6 x 11 mm | waist -> stem | ±13 deg |
| flick | pivot cylinder 8.8 x 7.5 mm | stem -> tail | ±13 deg |
| bite | pin hinge | head -> jaw | 0 to 20 deg |
| bellies, eyes, glints, stand | fixed | | |

## Clearances and walls

- Pivot cylinders in sockets: 0.45 mm per side. V opening 1 deg wider than
  the swing.
- Jaw lugs: 0.4 mm per side. Pin 2 mm in a 2.2 mm hole.
- Eyes 20 mm in 20.4 mm. Stand rod 6 mm in 6.2 mm.
- **Added**: minimum wall 1.2 mm on every part.
- **Added**: each pivot socket open on its top face so the cylinder slides
  in, closed by a 2 mm cap glued on top (proposed fix, not tested).

## Build in steps

1. One continuous body (tube through 4 points, diameters 50, 59, 40,
   17 mm), hammer, chin, fins. Review the shape from 3 views.
2. Cut the segments from that body, bound every cut. Review.
3. Joints, one line per joint. Review.
4. Colours as separate parts, eyes, glints, smile, gills.

## Checks

- Collisions across the full range of every joint.
- **Added**: assembly path of every joint, parts printed separately.
- **Added**: minimum wall on every part.
- Stays upright in Try it.

## Try it

Swim: neck, hips, swish, flick driven in turn with a 0.12 to 0.14 s lag,
then three bites of the jaw.

## Build it (**added**, not tested)

Print orientation per part, supports where needed (the head needs them in
any orientation), filament estimate, assembly order: stand, chest belly,
chest, head with jaw and pin, eyes, waist, stem, tail.
```

What the first build showed: no collision across every joint, Try it
plays to the end with the figurine upright. What measuring found
afterwards: head wall 0.0002 mm, waist wall 0.59 mm, four pivots that
cannot be assembled once printed. Nothing printed yet.
