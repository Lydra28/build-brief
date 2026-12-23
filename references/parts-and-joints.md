# Parts and joints

## Splitting

- One part per colour, material and moving body. The Lenny figurine has
  14 bodies for this reason: the chest and the waist each have a separate
  cream belly, the eyes and their white glints are separate prints (12
  part files, because eye and glint are used twice).
- Model one continuous body first, then cut each segment from it: the
  seams line up by construction.
- Cut moving bodies where the motion is, at the pivot.
- Give every part a descriptive name (`chest`, `jaw`, `pin`), never
  `part3`.
- A bought part (steel pin, magnet, screw) is listed as bought, with its
  real size, and the printed parts get a hole for it.

## Three checks, not one

A joint that shows no collision on screen can still be impossible to
assemble or to print. Ask for each, separately:

1. **Collisions** across the full range of every joint, at both limits.
2. **Assembly path**: how does each part get into the other once printed
   separately? A knob wider than the neck of a socket closed top and
   bottom can only exist on screen. Lenny's four pivots are exactly that.
3. **Minimum wall**, measured on every part, against the process minimum.

## Joint patterns

| Pattern | Use | Build it so it assembles |
| --- | --- | --- |
| Pivot cylinder in a socket | body segments swinging side to side | open the socket on one face so the cylinder slides in, add a cap or a snap lip, or print the pair in place with a free-moving gap |
| Pin hinge | jaw, lid, door | two lugs on one part, a slot in the other, one bought pin through both; pin hole slightly larger than the pin |
| Press-fit rod | stand, display base | rod on the base, hole a little larger in the part |
| Glued seat | two colours of one rigid body | fixed joint, flat contact face |

## Range of motion

- Every revolute joint gets limits in degrees. Lenny: neck ±8, three body
  joints ±13, jaw 0 to 20.
- The opening around the joint must be wider than the swing: Lenny's V
  openings are cut 1 degree wider than the limit.
- One line per joint (cut plane, radius, height, centre, angle, gap):
  changing a value updates both parts.

## Motion in Try it

- Drive joints with a small phase lag from head to tail (0.12 to 0.14 s in
  Lenny) so a chain of rigid parts reads as one swim.
- Rigid parts give a jointed-toy motion, not a bending skin. Say so in the
  brief.
