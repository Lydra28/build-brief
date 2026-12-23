# Brief template

Copy, fill, hand to the CAD agent. Every number has a unit; mark
`(default)` what the user did not choose.

```markdown
# <Object> build brief

Use: <what it does, who handles it>
Process: <FDM 0.4 mm nozzle, 0.2 mm layers, bed 220 x 220 x 250 mm>
Material: <PLA>, colours: <lime #bdff2e, cream #eef5cf, ink #23282b>
Overall size: <length x width x height mm>; the size that matters: <...>
Reference: <file or sketch, which view counts>

## Parts

| Part | Colour | Made by | Notes |
| --- | --- | --- | --- |
| <head> | <lime> | print | <flat face down> |
| <pin> | steel | bought | <2 mm x 28 mm> |

## Joints

| Joint | Type | Parts | Axis | Limits | How it assembles |
| --- | --- | --- | --- | --- | --- |
| <neck> | revolute, pivot in socket | chest -> head | vertical | -8 to 8 deg | <slides in from the top, 2 mm cap> |

## Clearances and walls

- Moving joints: <0.45 mm per side>
- Press fits: <0.1 mm per side>
- Minimum wall: <1.2 mm (default)>

## Build in steps

1. Overall shape only. Stop for review.
2. Split into parts and joints. Stop for review.
3. Details (eyes, gills, chamfers).

## Checks

- Walls thinner than [1.2 mm] on every part.
- Overlaps across the full range of every joint.
- Assembly path of every joint, parts printed separately.
- Stays upright in the Try it scene.
- Could it injure? <small parts / sharp edges / load>: flag it.

## Try it

<what moves, in which order, for how long>

## Build it

<part list with print orientation, bought parts, assembly order>
```
