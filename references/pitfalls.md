# Pitfalls

Format: symptom, cause, fix. From the Lenny build in 3D Builds in Claude
(December 2026) unless stated.

## Checks

- **No collision, yet not assemblable.** Four pivot cylinders are wider
  than the neck of sockets closed top and bottom; the 3MF lays the parts
  out separately on the bed, and no check flagged it. Fix: state the
  assembly path of every joint in the brief.
- **Walls far too thin, found only afterwards.** Head 0.0002 mm, waist
  0.59 mm. The wall check is not automatic and was never run during the
  build. Fix: give a minimum wall and ask for the check on every part.
- **Fast motion sweep misses things.** A quick sweep, one joint at a time,
  can miss a hit between two positions or with two joints moving together.
  The exact collision check over the full ranges is the one that counts.
- **Shape errors are not check errors.** Truncated fins and a too-thin
  chin were found on pictures, not by any check. Look at several views.

## Modelling

- **A cut with no depth limit** damages volumes far from where you meant
  (it cut the pectoral fins off). Bound every cut.
- **A profile with too few points** loses its character (a 4-point dorsal
  fin looked like a finger). Six points with a different radius per corner
  fixed it.
- **Sculpted parts are meshes.** The STEP export kept only the stand and
  the pin; the sculpted parts were left out (the tool says so in a note).
  Use STL or 3MF for sculpted parts.

## Numbers the tool shows

- **Weight**: the default figure is for solid parts (486.5 g), not the
  filament you will use (about 155 g at 2 walls, 15 % infill). Ask for the
  filament estimate.
- **Assembly origin is not part origin** (84 mm apart on Lenny). Measuring
  in the wrong frame gives wrong walls and gaps.
- **Supports**: the head needed supports in all six orientations; on its
  side was the least bad (about 576 mm2 supported).

## Try it

- The desk, books and mug are the tool's 3D set, not a photo.
- Simulated torques are a simulation, not a measurement.
- The action button only shows when the object is at rest.

## Not tested yet

Printing, the real fit of the clearances, joint strength, the Build it tab
content and print-in-place mode. No natural-language prompt has been
tested: the Lenny parts were written as code.
