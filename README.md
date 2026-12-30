# Obsidian — Delta skins

Textured matte-black controller skins for the [Delta emulator](https://deltaemulator.com/), designed to make the most of the iPad mini (8th generation) and iPhone Duo inner display.

Uncropped game screens, recessed bezels, graphite controls, and no unnecessary branding. **Standard** editions include on-screen gamepad controls; **Max** editions prioritize game display area for physical controllers.

## Colorways

- **Obsidian Noir** — the original matte-black skins below.
- **[Obsidian X-Ray](XRAY.md)** — smoked translucent hardware artwork, with higher-contrast controls.
- **[Obsidian X-Ray Dark](XRAY-DARK.md)** — heavier, cooler smoke tint with the same high-contrast controls; complete matching catalogue.

Each colorway offers 16 dual-orientation downloads (12 DS and 4 GBA), for 48 recommended downloads total. Colorways install independently. The original 12 portrait-only DS files remain available at their old URLs for compatibility.

## Nintendo DS

Each download contains **both portrait and landscape**. Choose a profile and a control edition; no separate portrait file is needed.

- **Balanced:** equally sized displays in landscape and in Duo Standard portrait.
- **Main:** larger top display in landscape and in Duo Standard portrait.
- **Touch:** larger touchscreen in landscape; shares the Balanced layout in Duo Standard portrait to keep the existing controls comfortable.
- On iPad mini and in Duo Max, all three profiles share the original portrait layout.
- Duo Standard portrait has a 26-point fold-centered gap between the game displays; the existing buttons retain their locations and sizes.
- All landscape editions include a screen-swap button (opposing arrows). Delta must support the `reverseScreens` input; where available, enable **Settings → Experimental Features → Reverse Controller Skin Screens**. If the function is unavailable on your build, select Main or Touch directly instead.

| Device | Layout | Standard | Max |
| --- | --- | --- | --- |
| iPad mini 8 | Balanced | [Download](skins/Obsidian-DS-Mini8-Landscape-Balanced.deltaskin?raw=true) | [Download](skins/Obsidian-DS-Mini8-Landscape-Balanced-Max.deltaskin?raw=true) |
| iPad mini 8 | Main | [Download](skins/Obsidian-DS-Mini8-Landscape-Main.deltaskin?raw=true) | [Download](skins/Obsidian-DS-Mini8-Landscape-Main-Max.deltaskin?raw=true) |
| iPad mini 8 | Touch | [Download](skins/Obsidian-DS-Mini8-Landscape-Touch.deltaskin?raw=true) | [Download](skins/Obsidian-DS-Mini8-Landscape-Touch-Max.deltaskin?raw=true) |
| iPhone Duo (inner) | Balanced | [Download](skins/Obsidian-DS-Duo-Inner-Landscape-Balanced.deltaskin?raw=true) | [Download](skins/Obsidian-DS-Duo-Inner-Landscape-Balanced-Max.deltaskin?raw=true) |
| iPhone Duo (inner) | Main | [Download](skins/Obsidian-DS-Duo-Inner-Landscape-Main.deltaskin?raw=true) | [Download](skins/Obsidian-DS-Duo-Inner-Landscape-Main-Max.deltaskin?raw=true) |
| iPhone Duo (inner) | Touch | [Download](skins/Obsidian-DS-Duo-Inner-Landscape-Touch.deltaskin?raw=true) | [Download](skins/Obsidian-DS-Duo-Inner-Landscape-Touch-Max.deltaskin?raw=true) |


#### iPad mini 8 — portrait (shared across profiles)

![iPad mini portrait layouts](previews/Obsidian-DS-Preview.png)

#### iPhone Duo inner display — portrait

![Duo fold-aware portrait layouts](previews/Obsidian-DS-Duo-Fold-Portrait-Preview.png)

#### iPad mini 8 — landscape

![iPad mini landscape layouts](previews/Obsidian-DS-Mini8-Landscape-Preview.png)

#### iPhone Duo inner display — landscape

![Duo inner landscape layouts](previews/Obsidian-DS-Duo-Landscape-Preview.png)

All DS editions retain the lower touchscreen, Delta menu, Start, Select and fast-forward. The labeled windows in the previews are placeholders for the actual game.


## Game Boy Advance

Each download supports **both portrait and landscape**. Standard has a D-pad, A/B, L/R and utility buttons. Max omits the gameplay controls for external controllers. All game windows preserve the 3:2 aspect ratio.

| Device | Layout | Standard | Max |
| --- | --- | --- | --- |
| iPad mini 8 | Portrait + landscape | [Download](skins/Obsidian-GBA-Mini8.deltaskin?raw=true) | [Download](skins/Obsidian-GBA-Mini8-Max.deltaskin?raw=true) |
| iPhone Duo (inner) | Portrait + landscape | [Download](skins/Obsidian-GBA-Duo-Inner.deltaskin?raw=true) | [Download](skins/Obsidian-GBA-Duo-Inner-Max.deltaskin?raw=true) |


#### iPad mini 8

![iPad mini GBA layouts](previews/Obsidian-GBA-Mini8-Preview.png)

#### iPhone Duo inner display

![Duo inner GBA layouts](previews/Obsidian-GBA-Duo-Preview.png)


## Installation

1. Download the appropriate `.deltaskin` file to your device.
2. Open it in Files, then share/open it with Delta.
3. In Delta, open **Settings → Controller Skins**, choose the console, and select Obsidian for the appropriate orientation. On Duo, use the inner-display layout.
4. For Max, connect and configure your physical controller in Delta.

The skins target full-screen play. Import a DS or GBA bundle once, then select the desired skin for **both** orientations in Delta's settings. Existing DS landscape filenames and identifiers are retained (even though their packages now also contain portrait layouts). Re-import updated bundles to replace the older landscape versions; the legacy portrait-only downloads remain unchanged at their original URLs. No outer-display or Split View layout is included.

## Layout specifications

DS portrait geometry:

| Device / edition | Upper / lower DS screen | Target scale (upper / lower) | Game display area |
| --- | ---: | ---: | ---: |
| iPad mini 8 — Standard | 1280 × 960 | 5× | 70.2% |
| iPad mini 8 — Max | 1440 × 1080 | 5.625× | 88.8% |
| iPhone Duo — Balanced / Touch Standard | 1296 × 972 each | 5.0625× | 50.2% |
| iPhone Duo — Main Standard | 1680 × 1260 / 1296 × 972 | 6.5625× / 5.0625× | 67.3% |
| iPhone Duo — Max | 1680 × 1260 | 6.5625× | 84.4% |

Landscape geometry is documented in the corresponding previews and JSON manifests.

These figures describe artwork and frame geometry against each device's physical resolution (1512 × 2316 and 1878 × 2670). Actual scaling can differ with Delta's rendering pipeline, system scaling, safe areas and emulator settings. Display area measures the rectangular game screens, not controls or bezels.

## Validation

The checked-in archives are verified against their manifests and checksums. An independent geometry test checks every shipped orientation, including extended touch targets, control-to-control separation, touch-screen correspondence and screen aspect ratio. The original DS portrait face-button clusters were slightly widened to eliminate overlapping rectangular targets; game screens, button sizes and other controls are unchanged. Initial DS portrait and Duo GBA X-Ray feedback came from real-device use. The fold-aligned Duo X-Ray Dark Standard portrait trials received positive device feedback; other colorways use the same geometry. Mini and Max portrait layouts and all landscape mappings are unchanged. Other combinations still need device testing.

## Build from source

The texture and buttons are procedurally rendered by Python. Layout JSON files contain the Delta mapping manifests. Each skin is a ZIP containing `info.json` and transparent, resizable PDF assets.

Requirements: Python 3.11 or newer and DejaVu Sans regular and bold fonts. On Debian/Ubuntu, use `sudo apt install fonts-dejavu-core`. On other systems, ensure the fonts are discoverable or set `OBSIDIAN_FONT_DIR` to the directory containing `DejaVuSans.ttf` and `DejaVuSans-Bold.ttf`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate.py
python -m unittest discover -s tests -v
```

The generator writes to `build/skins/` and `build/previews/` by default; it does not overwrite the checked-in downloads. Use `--device mini` or `--device duo` to restrict the target, `--system ds` or `--system gba` to select a console, or `--output PATH` for a different destination. Regenerated skins match the checked-in manifests and artwork; ZIP/PDF metadata and font rasterization may vary across environments.

## License

MIT. See [LICENSE](LICENSE).

This independent skin collection is not affiliated with Delta, Apple, or Nintendo. No game ROMs or game assets are included.

