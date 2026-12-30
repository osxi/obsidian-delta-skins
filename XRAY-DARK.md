# Obsidian X-Ray Dark

The heavier, cooler smoke tint keeps the exposed hardware visible without competing with the game or controls. The opaque, high-contrast graphite buttons, labels, DS screen-swap utility, and hitboxes are identical to [X-Ray](XRAY.md). The Dark skins have distinct identifiers, so they install alongside Noir and regular X-Ray.

**All 16 dual-orientation bundles are available**, plus four unchanged legacy DS portrait-only files. Standard includes touch controls; Max gives the game windows priority for physical controllers. The original Duo GBA Dark downloads are unchanged.

The chassis artwork is original stylized illustration informed by documented hardware, not a photograph or exact teardown reconstruction. The tint applies to the illustrated chassis, not the game displays.

## Nintendo DS — portrait + landscape

Each download bundles both orientations. Balanced has equal displays; Main prioritizes the top display; Touch prioritizes the lower display in landscape. Duo Standard uses a fold-centered gap in portrait, with Main's larger top display and the shared Balanced/Touch equal-screen geometry. Mini and Max retain their original portrait layouts. The screen-swap control is available in landscape on supported Delta builds.

Legacy portrait-only files are unchanged at their original URLs. Re-import a bundled skin and select it for both orientations; existing landscape identifiers are retained.

| Device | Layout | Standard | Max |
| --- | --- | --- | --- |
| iPad mini 8 | Balanced | [Download](skins/Obsidian-XRay-Dark-DS-Mini8-Landscape-Balanced.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-DS-Mini8-Landscape-Balanced-Max.deltaskin?raw=true) |
| iPad mini 8 | Main | [Download](skins/Obsidian-XRay-Dark-DS-Mini8-Landscape-Main.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-DS-Mini8-Landscape-Main-Max.deltaskin?raw=true) |
| iPad mini 8 | Touch | [Download](skins/Obsidian-XRay-Dark-DS-Mini8-Landscape-Touch.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-DS-Mini8-Landscape-Touch-Max.deltaskin?raw=true) |
| iPhone Duo inner | Balanced | [Download](skins/Obsidian-XRay-Dark-DS-Duo-Inner-Landscape-Balanced.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-DS-Duo-Inner-Landscape-Balanced-Max.deltaskin?raw=true) |
| iPhone Duo inner | Main | [Download](skins/Obsidian-XRay-Dark-DS-Duo-Inner-Landscape-Main.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-DS-Duo-Inner-Landscape-Main-Max.deltaskin?raw=true) |
| iPhone Duo inner | Touch | [Download](skins/Obsidian-XRay-Dark-DS-Duo-Inner-Landscape-Touch.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-DS-Duo-Inner-Landscape-Touch-Max.deltaskin?raw=true) |

## Game Boy Advance

| Device | Standard | Max |
| --- | --- | --- |
| iPad mini 8 | [Download](skins/Obsidian-XRay-Dark-GBA-Mini8.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-GBA-Mini8-Max.deltaskin?raw=true) |
| iPhone Duo inner | [Download](skins/Obsidian-XRay-Dark-GBA-Duo-Inner.deltaskin?raw=true) | [Download](skins/Obsidian-XRay-Dark-GBA-Duo-Inner-Max.deltaskin?raw=true) |

## Previews

The labeled windows are placeholders for the game displays.

### iPad mini 8

#### Nintendo DS — portrait

![iPad mini 8 Nintendo DS Portrait Dark skins](previews/Obsidian-XRay-Dark-DS-Mini8-Portrait-Preview.png)

#### Nintendo DS — landscape

![iPad mini 8 Nintendo DS Landscape Dark skins](previews/Obsidian-XRay-Dark-DS-Mini8-Landscape-Preview.png)

#### Game Boy Advance — portrait

![iPad mini 8 Game Boy Advance Portrait Dark skins](previews/Obsidian-XRay-Dark-GBA-Mini8-Portrait-Preview.png)

#### Game Boy Advance — landscape

![iPad mini 8 Game Boy Advance Landscape Dark skins](previews/Obsidian-XRay-Dark-GBA-Mini8-Landscape-Preview.png)

### iPhone Duo inner display

#### Nintendo DS — portrait

![iPhone Duo inner display Nintendo DS Portrait Dark skins](previews/Obsidian-XRay-Dark-DS-Duo-Fold-Portrait-Preview.png)

#### Nintendo DS — landscape

![iPhone Duo inner display Nintendo DS Landscape Dark skins](previews/Obsidian-XRay-Dark-DS-Duo-Landscape-Preview.png)

#### Game Boy Advance — portrait

![iPhone Duo inner display Game Boy Advance Portrait Dark skins](previews/Obsidian-XRay-Dark-GBA-Duo-Portrait-Preview.png)

#### Game Boy Advance — landscape

![iPhone Duo inner display Game Boy Advance Landscape Dark skins](previews/Obsidian-XRay-Dark-GBA-Duo-Landscape-Preview.png)

## Build and validate

With the [repository dependencies](README.md#build-from-source) installed:

```sh
python xray.py --tone dark
python -m unittest discover -s tests -v
```

Pass `--sync-layouts` to regenerate Dark manifests from their Noir counterparts after layout changes. Use `--device mini` or `--device duo`, or `--system ds` or `--system gba`, to restrict the build. Output defaults to `build/`.

The automated suite checks all shipped mappings, screen transparency, archive integrity, colorway identity, darker chassis treatment and artwork reproducibility. Duo GBA Dark and the fold-aligned Duo DS Standard portrait trials received real-device feedback; other combinations still need device playtesting.

See [artwork references](XRAY.md#artwork-and-references) and [LICENSE](LICENSE).

