# Voxel art

| File | What it is |
|---|---|
| `fox.vox` | The fox on its own, resting pose |
| `campsite.vox` | The whole campfire scene, fox included |
| `island.vox` | The finished spring island |
| `dragon.vox` | Ice dragon with its wings spread. Shaped from a 3D model made with Higgsfield |
| `dragon-flap.vox` | One wing beat of the dragon, 12 frames |
| `living-island.html` | The live island: drag to turn, pinch to zoom, New island for another one |

The `.vox` files are in MagicaVoxel format. They passed a format check but have not been opened in MagicaVoxel itself.

## Code
| Folder | Makes |
|---|---|
| `1-campfire-fox/` | Campfire fox loop, `fox.vox`, `campsite.vox` (called `scene.vox` there) |
| `2-living-island/` | `living-island.html` (called `index.html` there), `island.vox` |
| `3-ice-dragon/` | Ice dragon flight loop, `dragon.vox`, `dragon-flap.vox`. `raw/` holds the Higgsfield picture and 3D model |
| `4-island-meteor/` | The 60 second meteor film, picture and sound |

Each folder has its own guide. Those guides also list videos, GIFs, posters and sound files. They are not stored here, because the code makes them again.

The island and the film need three.js once: `cd vendor && npm install`, then `npm install` in the piece's `src` folder.
