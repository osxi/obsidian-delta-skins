# Obsidian X-Ray

A smoked-black electronic chassis, visible graphite shielding, copper flex cables, battery cells, mounting screws, cameras and circuit boards beneath opaque, high-contrast graphite control surfaces. The original Noir screen positions, aspect ratios, touch mappings and utility controls are unchanged. X-Ray installs independently alongside Noir.

**Validation:** includes the higher-contrast control treatment based on Duo GBA real-device feedback. The component artwork is locally subdued behind the controls. All shipped layouts pass the independent geometry audit. The Standard DS portrait A/Y buttons were moved outward slightly, on both Noir and X-Ray, to eliminate overlapping rectangular touch targets (screens and button sizes are unchanged). Other layouts retain their original mappings. Further device testing is welcome.

The artwork is original procedural illustration informed by publicly described hardware components. It is **not** a teardown photograph, an exact engineering drawing, or a claim to depict every component's precise position. The device does not physically become transparent. The original aspect-ratio-preserving game windows necessarily conceal much of the artwork in Max layouts.

## X-Ray Dark — Duo GBA pilot

A heavier, cooler smoke tint subdues the hardware artwork, rather than dimming the whole skin. Opaque high-contrast controls are identical to the regular X-Ray treatment. Dark installs alongside regular X-Ray with its own identifier, and both files include portrait and landscape.

| Device | Standard | Max |
| --- | --- | --- |
| iPhone Duo inner | [Download](skins/Obsidian-XRay-Dark-GBA-Duo-Inner.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-GBA-Duo-Inner-Max.deltaskin?raw=true) |

#### iPhone Duo — Dark portrait

![Duo GBA Dark portrait](previews/Obsidian-XRay-Dark-GBA-Duo-Portrait-Preview.png)

#### iPhone Duo — Dark landscape

![Duo GBA Dark landscape](previews/Obsidian-XRay-Dark-GBA-Duo-Landscape-Preview.png)

## Nintendo DS — portrait

| Device | Standard | Max |
| --- | --- | --- |
| iPad mini 8 | [Download](skins/Obsidian-XRay-DS-Mini8.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Mini8-Max.deltaskin?raw=true) |
| iPhone Duo inner | [Download](skins/Obsidian-XRay-DS-Duo-Inner.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Max.deltaskin?raw=true) |

## Nintendo DS — landscape

Balanced places equal-sized windows side by side; Main prioritizes the top display; Touch prioritizes the lower touchscreen. The original screen-swap button is preserved (requires a Delta build that supports it).

| Device | Layout | Standard | Max |
| --- | --- | --- | --- |
| iPad mini 8 | Balanced | [Download](skins/Obsidian-XRay-DS-Mini8-Landscape-Balanced.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Mini8-Landscape-Balanced-Max.deltaskin?raw=true) |
| iPad mini 8 | Main | [Download](skins/Obsidian-XRay-DS-Mini8-Landscape-Main.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Mini8-Landscape-Main-Max.deltaskin?raw=true) |
| iPad mini 8 | Touch | [Download](skins/Obsidian-XRay-DS-Mini8-Landscape-Touch.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Mini8-Landscape-Touch-Max.deltaskin?raw=true) |
| iPhone Duo inner | Balanced | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Landscape-Balanced.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Landscape-Balanced-Max.deltaskin?raw=true) |
| iPhone Duo inner | Main | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Landscape-Main.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Landscape-Main-Max.deltaskin?raw=true) |
| iPhone Duo inner | Touch | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Landscape-Touch.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-DS-Duo-Inner-Landscape-Touch-Max.deltaskin?raw=true) |

## Game Boy Advance

Each GBA file supports both portrait and landscape.

| Device | Standard | Max |
| --- | --- | --- |
| iPad mini 8 | [Download](skins/Obsidian-XRay-GBA-Mini8.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-GBA-Mini8-Max.deltaskin?raw=true) |
| iPhone Duo inner | [Download](skins/Obsidian-XRay-GBA-Duo-Inner.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-GBA-Duo-Inner-Max.deltaskin?raw=true) |

## Previews

All labeled windows are game-display placeholders. The images below are grouped by device and console.

### iPad mini 8

#### Nintendo DS — portrait

![iPad mini 8 Nintendo DS Portrait X-Ray skins](previews/Obsidian-XRay-DS-Mini8-Portrait-Preview.png)

#### Nintendo DS — landscape

![iPad mini 8 Nintendo DS Landscape X-Ray skins](previews/Obsidian-XRay-DS-Mini8-Landscape-Preview.png)

#### Game Boy Advance — portrait

![iPad mini 8 Game Boy Advance Portrait X-Ray skins](previews/Obsidian-XRay-GBA-Mini8-Portrait-Preview.png)

#### Game Boy Advance — landscape

![iPad mini 8 Game Boy Advance Landscape X-Ray skins](previews/Obsidian-XRay-GBA-Mini8-Landscape-Preview.png)

### iPhone Duo inner display

#### Nintendo DS — portrait

![iPhone Duo inner display Nintendo DS Portrait X-Ray skins](previews/Obsidian-XRay-DS-Duo-Portrait-Preview.png)

#### Nintendo DS — landscape

![iPhone Duo inner display Nintendo DS Landscape X-Ray skins](previews/Obsidian-XRay-DS-Duo-Landscape-Preview.png)

#### Game Boy Advance — portrait

![iPhone Duo inner display Game Boy Advance Portrait X-Ray skins](previews/Obsidian-XRay-GBA-Duo-Portrait-Preview.png)

#### Game Boy Advance — landscape

![iPhone Duo inner display Game Boy Advance Landscape X-Ray skins](previews/Obsidian-XRay-GBA-Duo-Landscape-Preview.png)

## Build and validate

With the [repository dependencies](README.md#build-from-source) installed:

```sh
python xray.py
python xray.py --tone dark --system gba --device duo
python -m unittest discover -s tests -v
```

The generator reads the existing Noir layout manifests and creates unique X-Ray identifiers. To regenerate the regular X-Ray layout manifests after changes to Noir, run `python xray.py --sync-layouts`. Add `--sync-layouts` to the Dark pilot command to regenerate its manifests. Generated downloads and previews go to `build/` unless an output path is specified.

## Artwork and references

All illustrations are generated independently by `xray.py`; no third-party photographs, illustrations, logos or product images are included. Hardware references were used only for factual component information:

- [Apple iPad mini (A20 Pro) repair manual](https://support.apple.com/en-la/128039)
- [Apple iPad mini (A20 Pro) recycler guide, p. 8](https://images.apple.com/mideast/recycling/recycler-guides/pdf/products/ipad/iPad_mini_A20_Pro_Recycler_Guide_English.pdf#page=8)
- [Apple iPhone Duo repair manual](https://support.apple.com/en-gb/127682)
- [Apple iPhone Duo recycler guide, pp. 9–10](https://images.apple.com/recycling/recycler-guides/pdf/products/iphone/iPhone_Duo_Recycler_Guide_English.pdf#page=9)
- [iFixit iPhone Duo teardown](https://www.ifixit.com/News/119895/iphone-duo-teardown)

See [LICENSE](LICENSE). This independent project is not affiliated with Apple, Nintendo, Delta, or iFixit.
