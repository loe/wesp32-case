# wESP32 case — 3D printable

A 3D printable version of the wESP32 case design from the
[wESP32 hardware page](https://wesp32.com/hardware/). The original SketchUp
models were shared there by wESP32 customers; this repo converts them to
print-ready STL and 3MF files.

![Preview](stl/wesp32-case-preview.png)

Two versions of the base are included, and both use the same lid:

- **DIN rail** (`wesp32-case-base-din.stl`): clips onto a 35 mm top-hat rail
  with the Ethernet cable pointing down. Also has looser board clips.
- **Wall mount** (`wesp32-case-base.stl`): the original design with screw ears.

## DIN rail version

![DIN rail version](stl/wesp32-case-din-preview.png)

- **Mounting:** hook the Ethernet end under the bottom lip of the rail, then push
  the top in until it clicks. To remove it, pull the tab on top upwards
  (it has a slot for a screwdriver) and tilt the case off.
- **Fitting the board:** slide the Ethernet end in first at a slight angle
  (2-6 degrees), then press the other end down between the two snap clips.
- **Printing:** 0.2 mm layers, floor down, no supports, no brim. The latch prints
  in place; pull the tab once to free it. PETG is a better choice than PLA for the
  springs and clips. About 1 h 30 min and 41 g of PETG on a Bambu H2D.
- **Latch:** the rail spacing (35.5 mm channel, 1.4 mm lip slot, 1.8 mm latch
  reach, 0.8 mm clearance around moving parts) matches a DIN clip whose fit test
  printed and latched well.
- **Board clips:** the original Ethernet-end slots had 0.1 mm of clearance and no
  room to tilt the board, so they snapped. They now have 0.3 mm plus a sloped
  lip, and the far-end clips are thinner and about twice as long.
- The fit has been checked in simulation; the first print of this version is
  under way. Clearances are constants at the top of `scripts/build_din_base.py`.

## Files

| File | What it is |
|---|---|
| `stl/wesp32-case-base-din.3mf` | Bambu Studio project for the DIN rail base (H2D, PETG, 0.2 mm, Textured PEI) |
| `stl/wesp32-case-din-plate.3mf` | DIN rail base and lid on one plate |
| `stl/wesp32-case-base-din.stl` | DIN rail base (99 × 63 × 38 mm including the latch tab) |
| `scripts/build_din_base.py` | Generates the DIN rail base from the converted case |
| `stl/wesp32-case-plate.3mf` | Wall-mount base and lid on one plate, ready to slice in Bambu Studio |
| `stl/wesp32-case-base.stl` | Base with screw-mount ears and board clips (122 × 63 × 32 mm) |
| `stl/wesp32-case-lid.stl` | Lid with 4 snap clips (90 × 63 × 17 mm) |
| `stl/5657-wesp32-box.stl` | Full converted case assembly, including the board model |
| `stl/5175-wesp32.stl` | Converted wESP32 board model (for fit checks, not for printing) |
| `5657-wesp32-box.skp` | Original SketchUp case design ([wesp32-box-sketchup.zip](https://wesp32.com/files/wesp32-box-sketchup.zip)) |
| `5175-wesp32.skp` | Original SketchUp board model ([wesp32-sketchup.zip](https://wesp32.com/files/wesp32-sketchup.zip)) |

## Printing

- Both parts are already oriented for printing: the base floor-down, the lid
  flipped so its flat top sits on the bed.
- No supports should be needed; the port openings in the base walls are short bridges.
- Units are millimetres.
- If the lid is too tight or loose, scale
  it by about ±1% in the slicer.

## How the files were made

The `.skp` files were converted to STL with [ImageToStl](https://imagetostl.com).
The case assembly was then split into its parts with
[trimesh](https://trimesh.org): the case shell, mounting ears and internal clips
were merged into the base, and the lid plate and snap clips into the lid. The
board and its components were left out of the printable parts.

## Credits

The case and board models were shared by wESP32 customers on the
[wESP32 hardware page](https://wesp32.com/hardware/) by Silicognition LLC.
That page doesn't say which board revision the models match or what license
they're under.
