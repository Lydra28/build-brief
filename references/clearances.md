# Clearances and minimum walls

Defaults to start from, not guarantees. Every printer differs: print a
coupon with the real clearance before the full object, then write the value
that worked in the brief.

## FDM, 0.4 mm nozzle (common starting points)

| Fit | Gap per side | Notes |
| --- | --- | --- |
| Press fit (rod in hole) | 0.1 mm | hole 0.2 mm larger in diameter |
| Snug, turns by hand | 0.2 to 0.3 mm | hinges with a bought pin |
| Free moving, printed together | 0.4 to 0.5 mm | print-in-place joints |
| Minimum pin printed in plastic | 3 mm diameter | thinner: use a bought steel pin |

Minimum wall: 0.8 to 1.2 mm, two to three line widths.

Laser cut: kerf depends on the machine and sheet; ask for it, never guess.

## Values from the Lenny figurine (CAD only, never printed)

Clearances as drawn, measured across the full range of motion where
stated:

| Where | Gap per side |
| --- | --- |
| Four pivot cylinders in their sockets | 0.45 mm (measured 0.45) |
| Jaw lugs, each side | 0.4 mm (measured 0.4) |
| Jaw pin, 2 mm steel in a 2.2 mm hole | 0.1 mm (not measured) |
| Eye, 20 mm in a 20.4 mm socket | 0.2 mm (not measured) |
| Stand rod, 6 mm in a 6.2 mm hole | 0.1 mm (not measured) |

Pivots: vertical cylinders, 23 x 20, 17 x 15, 12.6 x 11 and 8.8 x 7.5 mm
(diameter x height), limits ±8 and ±13 degrees, V opening cut 1 degree
wider than the swing.

Minimum walls measured afterwards against a 1.2 mm target: head **0.0002
mm** (between the smile groove and the mouth cut) and waist **0.59 mm**
fail; every other printed part is 2.48 mm or more (the bought pin was not
checked). The wall check was not run
during the build: run it on every part (see [pitfalls.md](pitfalls.md)).
