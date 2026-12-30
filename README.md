# Obsidian — Delta skins

Textured matte-black controller skins for the [Delta emulator](https://deltaemulator.com/), designed to make the most of the iPad mini (8th generation) and the iPhone Duo's inner display.

Two equal, uncropped 4:3 Nintendo DS screens. Recessed bezels, graphite controls and no unnecessary branding. Each device has a **Standard** edition for touch controls and a **Max** edition for a physical controller.

## Downloads

| Device | Standard (touch controls) | Max (controller) |
| --- | --- | --- |
| iPad mini 8 | [Download](https://github.com/osxi/obsidian-delta-skins/raw/refs/heads/main/skins/Obsidian-DS-Mini8.deltaskin) | [Download](https://github.com/osxi/obsidian-delta-skins/raw/refs/heads/main/skins/Obsidian-DS-Mini8-Max.deltaskin) |
| iPhone Duo (inner display) | [Download](https://github.com/osxi/obsidian-delta-skins/raw/refs/heads/main/skins/Obsidian-DS-Duo-Inner.deltaskin) | [Download](https://github.com/osxi/obsidian-delta-skins/raw/refs/heads/main/skins/Obsidian-DS-Duo-Inner-Max.deltaskin) |

Both editions retain the DS lower touchscreen, Delta menu, Start, Select and fast-forward controls. Max omits the D-pad, face buttons and shoulder buttons to expose more screen area.

## Preview

### iPad mini 8

![Obsidian Standard and Max layouts for iPad mini 8](previews/Obsidian-DS-Preview.png)

### iPhone Duo — inner display

![Obsidian Standard and Max layouts for iPhone Duo](previews/Obsidian-DS-Duo-Preview.png)

The labeled screen openings in these previews are placeholders; the installed skins display the actual game.

## Installation

1. Download the appropriate `.deltaskin` file to your device.
2. Open it in Files, then share/open it with Delta.
3. In Delta, open **Settings → Controller Skins → Nintendo DS**, then select Obsidian for the portrait layout. On Duo, choose the inner-display layout.
4. For Max, connect and configure your physical controller in Delta.

The skins are designed for full-screen portrait play; the Duo edition targets its fully unfolded inner display. No landscape, outer-display, or Split View layouts are included.

## Layout specifications

| Device / edition | Each DS screen | Target scale | Game display area |
| --- | ---: | ---: | ---: |
| iPad mini 8 — Standard | 1280 × 960 | 5× | 70.2% |
| iPad mini 8 — Max | 1440 × 1080 | 5.625× | 88.8% |
| iPhone Duo — Standard | 1536 × 1152 | 6× | 70.6% |
| iPhone Duo — Max | 1680 × 1260 | 6.5625× | 84.4% |

These figures describe the artwork and frame geometry against each device's advertised physical resolution (1512 × 2316 and 1878 × 2670, respectively). Actual pixel scaling can differ with Delta's rendering pipeline, system scaling, safe areas and emulator settings. Display area measures the combined rectangular game screens, not the controller or bezel.

## Build from source

The texture and button artwork are procedurally rendered by Python; the JSON files in `layouts/` are the Delta mapping manifests and the source of truth for screen and input positions. Each skin is a ZIP with `info.json` and a transparent, resizable PDF asset.

Requirements: Python 3.11 or newer and the DejaVu Sans regular and bold fonts. On Debian/Ubuntu, use `sudo apt install fonts-dejavu-core`. On other systems, ensure the fonts are discoverable or set `OBSIDIAN_FONT_DIR` to the directory containing `DejaVuSans.ttf` and `DejaVuSans-Bold.ttf`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate.py
python -m unittest discover -s tests -v
```

The generator writes to `build/skins/` and `build/previews/` by default; it does not overwrite the checked-in, tested downloads. Pass `--device mini` or `--device duo` to build only one pair, or `--output PATH` for a different destination. The regenerated skins match the checked-in manifests and artwork; ZIP/PDF metadata and font rasterization may vary across environments.

## License

MIT. See [LICENSE](LICENSE).

This independent skin collection is not affiliated with Delta, Apple, or Nintendo. No game ROMs or game assets are included.
