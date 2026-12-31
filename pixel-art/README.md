# Pixel art loops

| File | What it is |
|---|---|
| `fox.gif`, `fox-sheet.png` | Fox runner, and its 14 poses |
| `falls.gif` | Moonlit falls, the picture that `moonlit-river` grew out of |
| `2_falls_indexed.png`, `2_falls_cycles.json` | The same scene as one still image plus the palette ranges that turn to move it |
| `chest.gif` | Loot chest |
| `dragon.gif`, `dragon-sheet.png` | Ice dragon boss, and its 48 frames. Started as an AI video from Higgsfield |
| `src/` | Code for all four loops. The level's art code uses `p2_falls.py` |
| `raw/` | Still pictures taken from the dragon's AI video, which `p4_dragon.py` turns into sprites |

Show the images with `image-rendering: pixelated`.

## Rebuild
In `src` (needs numpy and Pillow; give each script a path for its preview sheet):

    python3 p1_scene.py sheet.png     # 1_fox_run.gif and sprite sheet, uses p1_fox.py
    python3 p2_falls.py sheet.png     # 2_moonlit_falls.gif
    python3 p3_chest.py sheet.png     # 3_loot_chest.gif
    python3 p4_dragon.py sheet.png && python3 p4_scene.py sheet.png     # 4_ice_dragon.gif and sprite sheet

These write large versions into this folder, which git ignores. The small loops listed above are the same animations at one pixel per art pixel (`web.py` makes them in the folder it is run from, one level below the large ones).
