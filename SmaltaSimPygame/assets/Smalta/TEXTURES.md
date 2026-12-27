# New station artwork

The source folders are in the solution root. Their names are misleading: both contain LO01 Smalta artwork. Per the user's clarification, RLS ONC keeps its existing assets.

| Runtime asset | Source |
| --- | --- |
| `Backgrounds/LO01P.png` | `NewFramesSmalta/2.png` (clean panel without baked-in controls) |
| `Backgrounds/LO01R.png` | `NewFramesOnc/3.png` |
| `Backgrounds/LO01I_LO01K.png` | `NewFramesOnc/1.png` |
| `Controls/ToggleOn.png`, `ToggleOff.png` | `NewFramesSmalta/Рычаг2.1.png`, `Рычаг2.2.png` |
| `Controls/LeverOn.png`, `LeverOff.png` | `NewFramesSmalta/Рычаг2.6.png`, `Рычаг2.7.png` |
| `Controls/ButtonOn.png`, `ButtonOff.png` | `NewFramesSmalta/Кнопка2.4.png`, `Кнопка2.5.png` |
| `Controls/StepWheel.png` | `NewFramesSmalta/Рычаг2.3.png` |

Backgrounds already matched these sources pixel-for-pixel when this task was performed. Controls were added as RGBA PNGs with unchanged source pixels. Skins are assigned per instance, preserving the shared artwork used by other devices. Scaling preserves aspect ratio and existing hit boxes.

Alternative images containing baked-in controls and isolated component close-ups are deliberately not used as replacement full-panel backgrounds.

## Interface correction (assembled reference)

The preceding description records the initial import. It is superseded for LO01-P
geometry: `devices/smalta_layout.py` now calibrates mounting centres and hit boxes
against the assembled `NewFramesSmalta/LO01P.png`, uniformly mapped to the canvas.
The assembled image is a visual reference, not a replacement background.

Additional runtime artwork:
- `CreamToggle.png`: `NewFramesSmalta/Рычаг1.2 (3).png`, central cream toggles;
- `Brightness.png`: copy of `StepWheel.png`, brightness knob;
- `PanelLeverOff.png`: black mounting plates/curved lever isolated from the assembled
  example; turquoise paint is removed;
- `PanelLeverOn.png`: vertically flipped derived lever state, not a separate photograph.

Released buttons are always drawn. Source panel lettering is retained rather than
printed a second time by lightboxes. Textures remain instance-local; other stations'
class caches are unchanged. See `UI_INTEGRITY.md` for automated checks and limits.
