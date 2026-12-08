# wESP32 case — 3D printable

A 3D printable version of the wESP32 case design from the
[wESP32 hardware page](https://wesp32.com/hardware/). The original SketchUp
models were shared there by wESP32 customers; this repo converts them to
print-ready STL and 3MF files.

![Preview](stl/wesp32-case-preview.png)

## Files

| File | What it is |
|---|---|
| `stl/wesp32-case-plate.3mf` | Base and lid on one plate, ready to slice in Bambu Studio |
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
- The snap-clip fit hasn't been tested. If the lid is too tight or loose, scale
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
