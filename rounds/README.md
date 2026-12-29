# סטטוס נוכחי: adding a filmed date

The page keeps one folder for every date that was filmed, `site/status/<yyyy-mm-dd>/`, and the list `site/status/index.json`. A new date is only added. `round.py` refuses to write over a date that is already there.

| File | What it holds |
| --- | --- |
| `model.glb` | The site on that date, metres, same zero as the planned building |
| `light.jpg` | Light of the large surfaces, computed in Blender |
| `nav.json` | Ground heights and what cannot be walked through |
| `map.jpg` | The site from above (kept with the date, not shown in the page) |
| `piles.json` | Optional pile marks. Read from the foundation plan, so not in this repository |

`index.json` holds the text of each date: what is seen, the stages (`done`, `work`, `none`), what the film did not show, the starting points for walking.

## A film from the page

The button הוספת תאריך (shown only to the owner, only in the page hosted on claude.ai) takes a date and a 360 film. `site/film.js` cuts the film into parts of up to 30 MB without encoding it again, the page stores the parts and a line about them, and a scheduled task calls Claude to build the date by the steps below. `join.py` puts the parts back together. The film, its parts and their ids never go into this repository.

## Steps for a new film

1. Solve the film and lay it over the surveyor's map (the measuring scripts are not part of this repository).
2. Copy the scene script of the last date, `scene_<date>.py`, and change what changed on site. Things are placed with `kit.py` and `car.py`.
3. Compare with the film from the same camera places: `state.py <scene> render out frame:heading:pitch:fov`.
4. `state.py <scene> bake out/a 72`, then `light`, `map` and `glb`, then `npm/pack.mjs` on the glb.
5. Write `rounds/<date>.json` and run `round.py <scene> <json> <light> <model> <map> ../site`.
6. `model/pub.py` and `npm/single.mjs` pick up every date by themselves.

`KOKIS_ROUNDS` names the folder that holds the scene scripts, `levels.py` and the textures.
