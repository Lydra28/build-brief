---
name: build-brief
description: "3D build agent - turns an object idea into a build brief in millimetres, ready to hand to 3D Builds in Claude (or any CAD agent): overall size, split into printable parts, joints with clearances and range of motion, minimum walls, checks to ask for, the Try it scene and the Build it output. After the build, checks the STL, 3MF or STEP export with tools/check_export.py. Learned from building an articulated 14-part figurine, including what its checks missed. Triggers: build-brief, 3D Builds, brief my part, CAD brief, constraints in mm, articulated figurine, print-in-place, tolerances, clearance, hinge, ball joint, check my STL, check my STEP."
---

# build-brief

Overview: [README.md](README.md). Worked example:
[examples/lenny.md](examples/lenny.md).

The job is the brief, not the model: every line is a size, a clearance, a
limit or a check. Writing it in numbers is an untested assumption: no
natural-language brief has been tried yet (the Lenny parts were written as
code).

## 1. Input

Before writing anything, collect the following (one question at a time if
something is missing):

- **Object and use**: what it is, who handles it (a child? a load?), what
  moves.
- **Process**: FDM print (nozzle, layer height, bed size), resin, laser
  cut (sheet thickness), CNC or cardboard. Clearances depend on it.
- **Material and colours**: one colour = one part, unless the printer is
  multi-material.
- **Overall size** in mm, and the one size that matters most (fits a hand,
  a shelf, a bed).
- **Reference**: sketch, SVG, photo or an existing file (STEP, STL, 3MF,
  OBJ, SVG, DXF). Say which views count.

Never guess a size the user cares about. Everything else gets a stated
default from [clearances.md](references/clearances.md).

## 2. Split into parts

Rules: [parts-and-joints.md](references/parts-and-joints.md).

- One part per colour, per material and per moving body.
- Each part has a flat face to print on and no overhang past 45 degrees
  without saying so.
- Name every joint: fixed (glued, press-fit), revolute (hinge, knob in a
  socket) or slider, with its axis and its limits in degrees or mm.
- Bought parts (pins, magnets, screws) are listed as bought, with their
  real diameter.

## 3. Write the brief

Template: [brief-template.md](references/brief-template.md). Order: size,
parts table, joints table, clearances, minimum walls, what Try it should
show, what Build it should list, checks to run. Every number has a unit.
Mark what is a default and what the user chose.

Ask the CAD agent to build in steps you can review (overall shape, split,
joints, details), not everything at once: errors are cheaper early.

## 4. Checks to ask for

No collision on screen does not mean it assembles, and neither means it
prints. Three separate checks ([parts-and-joints.md](references/parts-and-joints.md)):

- **Collisions** between parts across the full range of every joint, at
  both limits, not only at rest.
- **Assembly path** of every joint: how each part gets into the other once
  printed separately (open socket, cap, snap lip, or printed in place).
- **Minimum wall** on every part against the process minimum. It is not
  automatic: ask for it.

Also: joint limits that match the cut-outs, the object stays upright in
the Try it scene, and anything that could injure (small parts, sharp
edges, load-bearing) is flagged with a recommendation for a qualified
review.

## 5. After the build

- Run `python <skill folder>/tools/check_export.py <file> --bed <x>x<y>x<z>
  --parts <n>` on every export: closed mesh, normals, size in mm, fits the bed, and a
  STEP that kept all its parts.
- Sculpted parts are meshes: a STEP export can leave them out. Use STL or
  3MF for them. STEP can also keep data from parts you deleted: send STL
  or 3MF when the design is confidential.
- Print a clearance test coupon before the full object. Passing the CAD
  checks does not mean the print works.
- Write what failed and how it was fixed in
  [pitfalls.md](references/pitfalls.md).

## 6. Honesty

Say "not printed" until it is printed. Never claim a strength, a fit or a
print time you did not measure.
