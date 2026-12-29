# אשכול גנים הרב קוקיס: מודל תלת־ממד

סיור תלת־ממדי באשכול הגנים ברחוב הרב קוקיס, בת ים (BY_01), להתמצאות ולהבנת הפרויקט. לא לביצוע ולא למדידה.

## Layout

| Folder | Contents |
| --- | --- |
| `site/` | The viewer: `index.html`, the model (`model-s.glb`), baked light and room data |
| `site/status/` | The site as it was on every filmed date, one folder a date (tab סטטוס נוכחי) |
| `rounds/` | Scripts that build a filmed date and add it to the page, see [rounds/README.md](rounds/README.md) |
| `model/` | Python scripts that build the geometry, textures and light, plus browser checks |
| `work/` | Scripts that read the architect's drawings (their output is not saved here) |
| `npm/` | Model compression and the single-file offline HTML packer |

The architect's drawings, renders and specifications, and data extracted from them, are not in this repository. The viewer works without them. Rebuilding the geometry (`build.py`) and `verify.py` need them in `src/`, `dxf/` and `work/`.

## View the tour

```bash
cd site && python3 -m http.server 8000
```

Open http://localhost:8000. This needs internet access for three.js and the font.

## Make the offline HTML file

```bash
cd npm && npm ci && mkdir -p ../out && node single.mjs ../out/kokis.html
```

The result (about 25 MB, with every filmed date) opens in any modern browser without internet access.

## Rebuild the model

Run from `model/`, after `pip install -r ../requirements.txt`:

1. `tex.py`: textures and `swatches.json`
2. `zpoly.py`, then `build.py`: geometry, `kokis.glb` and `probes.pkl`
3. `bake.py <0-3> <samples> <threads>`: light for each floor and the exterior, about 34 minutes in total on 4 cores
4. Copy `kokis.glb` to `final_geom.glb` and `probes.pkl` to `final_probes.pkl`, then run `post.py`
5. From `npm/`: `node pack.mjs ../model/final_geom.glb ../site/model-s.glb`
6. `sizes.py`: updates file sizes in the viewer

Checks: `verify.py` compares walls with the plans, `test.js` renders rooms, and `walk.js` tests walking, stairs and phone layout. `pub.py` makes the variant used for the hosted link.
