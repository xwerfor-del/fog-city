# مدينة الضباب - build notes
Artifact slug febcbb4f-b309-48d5-a95b-b26448c3376c. London 1930s noir, own design (never copy Nocturne: Patch licence).
Build: python3 build.py <zone> [fast] -> pack.py <zone> -> bundle.py -> out/. Zones: zone_square.py, zone_alley.py. Runtime: city/. Tests: t.cjs (shots), c.cjs (touch). Server: python3 -m http.server 8124 in /home/claude.
Coordinates: x, y up, s=-z. Alley s>-3, square s -39..-3, avenue to s -60 (barrier; clock tower at s -86).
Parts: 1 controls+square (done) | 2 river+tower+harbour (done: zones river, tower; lift via ACTS, fy = floor height) | 3 fight tower, church+graveyard, metro tunnel, 10-15 rooms, rooftops | 4 combat + abilities (40 + 3 legendaries) | 5 caches, slots, binoculars, tournaments | 6 online via Firebase, start with 2 players
Zones load in order square, tower, alley, river (bundle.py). Mirror pass is plane y=0, water y=-4.5 reuses it. e.cjs tests river walking.
UPDATE (stages 1-3 built): city/game.js is inlined into main.js by bundle.py at //GAME (same scope). chunk.py must run after pack.py (cells + LOD order), lodw/lod.mjs makes herolod.bin. Smooth mode = reflection probes (PB list), nice = planar mirror. Tests: lib.cjs + g1..g6.cjs (window.run(n) steps the game). SAFE zone = hotel door x21.6 s-28.5 (s=-z!). node_modules here has its own three@0.170.
Next: stage 4 online (GitHub Pages + Firebase, voice, club, alliance), stage 5 big city + train, stage 6 rest.
LOOK pass: relic/relic.py (5 power objects + medal: img=Cycles art, glb=game model), relic/ui.py (slot, lid, bezel, leather, corner, niche), site/ui/*.webp packed into square pack and exposed as IMG[name] + CSS --name. city/look.js = effects, inlined at //LOOK. char/build2.py makes hero2.glb (UAL1+UAL2 clips, closed fists) -> site/hero.glb. Tests h1..h5, g7.

## المدينة الكبيرة (city.py + city/town.js)
city.py -> site/c<k>.bin + site/city.json ثم `chunk.py` ثم `bundle.py` (pack خامس: city). props/pack.py -> site/props.bin. واجهات facade/*.png -> site/t/f_*. الرؤية: look360 شعاع على شبكة 2م. القطار TR/trainAt من الساعة الحقيقية.
