# Duo Main corner and integer scale trial

Both X-Ray Dark Standard skins bundle the existing Main landscape layout with the new portrait. Landscape assets and mappings are unchanged. Each trial has a new identifier, so both install alongside the current Main skin.

| Trial | Upper DS display (native pixels) | Lower DS display (native pixels) | Download |
| --- | --- | --- | --- |
| Fill | 1644 × 1233 | 1296 × 972 | [Skin](Obsidian-XRay-Dark-DS-Duo-Inner-Main-Corner-Trial-Fill.deltaskin?raw=true) |
| Integer | 1536 × 1152 (6×) | 1280 × 960 (5×) | [Skin](Obsidian-XRay-Dark-DS-Duo-Inner-Main-Corner-Trial-Integer.deltaskin?raw=true) |

Both retain the 26 pt crease gap centered at y=445. The chassis rails have more rounded corners and a dark perimeter gutter. Fill slightly insets the top game window to keep the bezel clear; combined game area is 97.34% of the previous Main portrait. Integer keeps 88.80% of the previous combined area. The D-pad shifts 8 pt inward for a conservative rounded-corner touch-target clearance test; all other buttons and their sizes are unchanged.

The geometry audit, exact transparency masks, archive integrity, unchanged landscape bytes, native integer-scale dimensions and clearance under an assumed 72 pt corner radius passed locally. The actual physical corner radius was not measured, and real-device visual verification is still required.

![Fill portrait](Obsidian-XRay-Dark-DS-Duo-Inner-Main-Corner-Trial-Fill.png)
![Integer portrait](Obsidian-XRay-Dark-DS-Duo-Inner-Main-Corner-Trial-Integer.png)

Rebuild from the repository root: `python experiments/duo-integer-corners-preview/build.py`.
