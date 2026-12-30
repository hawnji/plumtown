# Plumtown (working title)
**Play it: https://hawnji.github.io/plumtown/**

An original city builder in the spirit of early 1990s console city games. All names, art, text and music are its own.
- `game/` is the published page: `sim.js` city rules, `view.js` drawing, `game.js` controls and panels, `sound.js` music and effects, `art/` painted atlases.
- `art/` holds the Python that paints everything. `python3 export.py ../game/art` rebuilds the atlases (needs Pillow and numpy, about 15 seconds). It grew out of `street-art-test/source`.
- `tests/` : `node t3.js` plays two cities without a browser; `c.js`, `f.js`, `b.js` drive the real page with Playwright (serve `game/` on port 8123 first).

## Bigger maps
- Maps are 64, 128 or 256 tiles a side (`Sim.SIZES`). `Sim.expand(n)` gives a running city more land. The first release's saves (`v:1`) still load.
- `game/metropolis.json` is the ready-made big city. Rebuild it with `node tests/demo.js game/metropolis.json` whenever `KIND`, the name lists or the save layout change, because the packed save refers to them by position.
- `node tests/v1.js` checks old saves and expansion (set OLD to a first-release `sim.js`), `g.js` drives saves and map sizes in the page, `m.js [phone]` and `prof.js` measure the metropolis, and `big.js` is a population stress run.

## Joined lots and big public buildings
- `Sim.join` turns four neighboring lots (2 by 2) into one building of the top level in `BIG`. New entries in `KIND` must go at the end, because packed saves refer to kinds by position.
- Their art is in `art/street.py` (from "four lots joined into one") and packed separately as `street-large`.
- `node tests/join.js` checks that everybody keeps their home and job through a merge; `big-buildings.js` takes pictures of them in the page.

## Traffic and transport
- The rules are in `sim.js`: road classes, junctions, travel times, bus, train, subway and ferry lines, and freight. Saves are now version 3; versions 1 and 2 still load.
- Their art is `art/transport.py`, packed separately as `street-move`.
- `node tests/transit.js` checks each kind of transport against the same town without it. `tr.js <save> <days>` prints traffic figures for a saved city, `tools.js` lays every tool with a real mouse, `ph.js` and `tw.js` take pictures, and `spike.js` lists slow steps.

## The web page
The `gh-pages` branch holds a copy of `game/` and is what https://hawnji.github.io/plumtown/ serves. After changing `game/` on `main`, update the page with:

    git subtree split --prefix game -b pages && git push -f origin pages:gh-pages && git branch -D pages

To play on your own computer, run `python3 -m http.server 8123` inside `game/` and open http://localhost:8123.

## Also here
- `street-sample/` is the first art sample, with the Python that painted it.
- The fonts in the `fonts` folders come from Google Fonts and keep their own licenses.
