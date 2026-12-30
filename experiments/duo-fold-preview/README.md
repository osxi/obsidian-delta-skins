# Duo inner DS crease-alignment trial

This is an experimental device-testing build, not part of the released skin catalog. Both files use X-Ray Dark Standard controls and include the unchanged Balanced landscape layout. Each has a trial-only identifier, so existing skins do not need to be removed.

Portrait assumes the physical crease is horizontal at the center of the full 626 × 890 pt display (y = 445 pt). Both designs leave a 26 pt gap between the active displays (y = 432–458), leaving the game windows clear of the fold if that assumption is correct.

| Portrait layout | Top window (pt) | Touch window (pt) | Download |
| --- | --- | --- | --- |
| Equal | 432 × 324 | 432 × 324 | [Skin](Obsidian-XRay-Dark-DS-Duo-Inner-Fold-Trial-Equal.deltaskin?raw=true) |
| Large Top | 560 × 420 | 432 × 324 | [Skin](Obsidian-XRay-Dark-DS-Duo-Inner-Fold-Trial-Large-Top.deltaskin?raw=true) |

The existing control size, location and hitboxes are unchanged; the lower touchscreen tracks the relocated game display. The landscape PDF and layout are identical to the published Balanced Standard variant. The package contains both orientations.

![Equal portrait](Obsidian-XRay-Dark-DS-Duo-Inner-Fold-Trial-Equal.png)
![Large Top portrait](Obsidian-XRay-Dark-DS-Duo-Inner-Fold-Trial-Large-Top.png)

Build from the repository root with `python experiments/duo-fold-preview/build.py`. The ZIP integrity, PDF dimensions and screen masks, control geometry, and landscape byte equivalence were checked locally; actual crease alignment must be confirmed on a device.
