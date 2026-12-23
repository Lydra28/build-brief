# build-brief

A 3D build skill for coding agents (Claude Code and any agent that reads
`SKILL.md`). You describe an object, it writes a build brief in
millimetres that a CAD agent can follow, such as 3D Builds in Claude: parts,
joints, clearances, minimum walls and the checks to run. After the build,
a small tool checks your STL, 3MF or STEP export.

It comes from building Lenny, an articulated 14-part hammerhead figurine,
in 3D Builds in Claude. The model passed the collision check across every
joint's range. Measured afterwards, it had two walls under 1.2 mm, and by
our measurements four joints cannot be assembled once printed without
forcing or breaking (deduced, not printed). This skill asks for those
checks up front. **Nothing has been printed yet** and no natural-language
brief has been tested: the clearances are a starting point, not a promise.

## How it works

1. **Input**: object, use, process (FDM, resin, laser, CNC, cardboard),
   material, overall size, reference. One question at a time when
   something is missing.
2. **Split**: one part per colour, material and moving body; every joint
   named, typed and limited.
3. **Brief**: sizes, parts table, joints table, clearances, walls, build
   steps, checks, Try it scene, Build it list
   ([template](references/brief-template.md)).
4. **Check the export**: `tools/check_export.py`.

## What's inside

- `SKILL.md`: the entry point the agent reads.
- `references/`: clearances, parts and joints, brief template, pitfalls.
- `examples/lenny.md`: a brief written after the Lenny build, never used
  as a prompt.
- `tools/check_export.py`: export checker, Python standard library only.

## Install

Clone it into your agent's skills folder. For Claude Code:

```bash
git clone https://github.com/Lydra28/build-brief ~/.claude/skills/build-brief
```

Then ask for it by name ("build-brief: a phone stand with a hinge") or
describe the job.

## Tools

```bash
python tools/check_export.py part.stl --bed 220x220x250
python tools/check_export.py part.3mf part.step --parts 12
python -m unittest discover -s tools
```

What it checks: size in mm, triangle count, closed mesh, inverted normals,
degenerate triangles, fit on the print bed (STL, 3MF); schema, unit and
solid count against the expected distinct parts (STEP). On the Lenny
exports it finds 129.1 x 208.1 x 150 mm, 79,714 triangles and 14 shells in
the STL, and only 2 solids out of 12 distinct parts in the STEP.

## Limits

- It writes the brief and checks files. It does not model, slice or print.
- 3D Builds in Claude is a product by Anthropic; this project is not
  affiliated with it.
- Anything that could injure (small parts, load-bearing, for children)
  needs a qualified review, whatever the CAD checks say.

## License

[Apache License 2.0](LICENSE). See [NOTICE.md](NOTICE.md).
