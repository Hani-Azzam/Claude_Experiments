# Level two: plan of the chase, round two

Picture: `map.png`. Films of the grey box on the drawn ship: `ship-fight-upright.mp4`, `ship-fight-sideways.mp4` (38 s, one run of a programmed player, real hero, real times). **Every player below is a computer program. No person has played this yet.** What is not mentioned here stays as in `work/level2/chase/plan.md`.

## What is new
1. **Running into him is a catch.** No button, no sign for it. 15 px, on firm ground, standing or fallen.
2. **Second catch in the city = level complete.** No button, no question, no "to the ship".
3. **Recommended: the early win gets rarer, from 1 in 4 to about 1 in 6**, and it nearly always happens close to the harbour. Practice brings it to 1 in 2. Reasons in section 1.
4. **No sea before the last corner** (x 6488). The harbour quarter is now a lane between high houses; the two gaps are dyers' basins full of bright dye.
5. **The ship is 920 px long**, 764 of them deck. Each wave has its own part of it; the thief flees ahead, so the player finds it piece by piece.
6. **The fat pirate claps when near and throws barrels from afar.** Still exactly three hits.
7. A fault of round one is found and removed: sideways the early catch was much rarer. The flying blade cut ropes and oil jars far ahead where nobody stood below them, and a wide picture lets it fly farther. Now it only makes them swing unless the thief is right there. Good player before: 45 upright, 28 sideways. With this rule alone: 72 and 71. With the new numbers: 25 and 35.

## 1. Is 1 in 4 early wins still right? No: about 1 in 6
| Early win, of 100 | Beginner | Average | Good | All three | Knows the level by heart |
|---|---|---|---|---|---|
| As strong as in round one, blade fault removed | 9 | 19 | 51 | **26** | 81 |
| **Recommended, upright** | 8 | 12 | 25 | **15** | 52 |
| Recommended, sideways | 7 | 15 | 35 | 19 | 58 |

- **Why rarer:** an early win now ends the level. Whoever gets it does not see the ship, the three waves and the fat pirate, the biggest part of the level. In round one nearly half of the good players would have missed it on their first go.
- **Why not never:** it is the first ending the user described, and it must be a real one. Who knows the ropes, oil jars and the places where he stumbles gets it every second time. So it becomes the prize for coming back.
- **Where:** of the early wins of a good player two thirds come in the harbour lanes, the typical one at x 6256 after 65 s. So even the early winner has seen almost the whole city. In round one most came in the workshops.
- **One number** sets it: `TRIP2` in `code/chase.js` (now 0.24; higher = more early wins). To be set again after the first real games.
- **The end picture of an early win** is a full win: he lifts him up, coins rain, "Level complete", time, coins. No hint that something was missed.

Who never caught him before the gangway runs into him there, is pushed off, and the ship is the second catch. That stays.

## 2. The city
Layout, tricks, toys, gates at x 2610 and 5390, lamps and the thief's way of running stay as in round one. Changes:

| Number | Was | Now | Why |
|---|---|---|---|
| `TRIP2` time he loses after the first catch | 0.32 | 0.24 | section 1 |
| `TIRES2` px until he is tired after the first catch | 3000 | 5200 | he weakens only near the harbour |
| `BREATH2` seconds he can sprint | 3, later 2.4 | 4, later 2.4 | the same |
| `SPARE` | none | 1 | blade fault, see above |

**No sea.** The rule for the painters: nothing of sea, horizon over water, masts or harbour left of x 6488. Sideways the picture reaches 268 px ahead of a running hero, so it first shows at about x 6220, upright at 6330: about 2 s before the end of the street. This fits `round2/ship` (reveal). Gulls may be heard from 5450 on.

**Platforms** (awnings, roofs, lofts, cargo, barrels, roof of the deck house, mast basket): a slam breaks them and they stand again after 8 s. Tried with all 32: back after 7.99 s each. And nobody needs them: with every platform gone from the start all 180 of 180 programs arrived.

## 3. The ship
Places are those of the drawn ship (`round2/ship`; level x = ship x + 6710). She lies with her **bow** to the quay, so the fight goes from bow to stern. Turned round, only the names change.

| Part | Level x | Ground | What is there | Thief |
|---|---|---|---|---|
| Gangway | 6704-6855 | up 250 to 218 | no gap | runs across |
| **Bow**, wave 1 | 6846-7092 | 218, down to 244 | lamp 6866, fore mast, steps | sits on cargo heap 1 (x 7092) |
| **Waist**, wave 2 | 7106-7358 | 244 | lamp 7116, mast basket (78 px up, by way of the cargo at 26 and 50) | sits on heap 2 (x 7358) |
| **Stern**, wave 3 | 7372-7610 | 244, poop 214 | lamp 7380, barrels, deck house with the octopus door (7444), poop | stands at the very end, 7598 |

**The heaps** work like the two gates: 70 px high, he tips them over behind him and mocks from the top, out of reach. They fall when the wave is beaten, or break after 14 points of blows. Who breaks one early only makes the fight wider; the next wave still waits until the last one is beaten and he has walked on. No waiting between waves: the way to the next part is the pause. 3 health back after each wave.

**Waves.** Thieves with daggers stand at their posts and wake when he is 150 px away, or after 2.2 s in which nobody fights. So he goes to them and the fight moves. Some climb over the rail behind him.

| Wave | Who | There at once | Places (ship x), in this order | Program needs |
|---|---|---|---|---|
| 1 | 8 thieves | 4 | 226 275 300, behind, 326 356, behind, 346 | 8 to 9 s |
| 2 | 8 thieves, 2 pot men | 5 | 446 474, pot 622, 502, behind, 536 568, pot 602, behind, 612 | 10 to 11 s |
| 3 | 2 fat pirates, 8 thieves, 2 pot men | 5 | pirate at the door, 702 726, pot 878, behind, 790, second pirate at the door, 852 876, pot 884, behind, 890 | 16 to 19 s |

- A new one comes at the earliest 1.5 s after the one before. **Never two fat pirates at once.** Never two things in the air: 1.5 s between pots and barrels of the whole ship.
- The beaten ones crawl over the rail and jump into the sea within 1.5 s. In the film one sees why: 30 people would cover the deck.
- **His entrance.** Wave 2 is beaten, silence, thumping. The door bursts, and his first barrel breaks heap 2 from behind (1.9 s). It hurts nobody, and everybody has seen what he throws.
- **Camera:** in the fights the hero stands in the middle, not at the left third. When a pirate lifts a barrel the picture moves so that both are in it: 150 px apart fit into an upright picture of 195. Without this a barrel could come from outside the picture. This must be built; the grey box has no such camera.
- **Who stands on top of things:** thieves climb up after 2 s. In the grey box they do not yet, they only wait below; the programs slam down on them.

**Last grab.** The last one falls, the thief stands at the end of the ship with shaking knees (1 s), and running into him wins.

| 200 runs, upright | Beginner | Average | Good |
|---|---|---|---|
| Time on the ship | 44 s | 39 s | 37 s |
| Hits taken: dagger / barrel / clap / fire | 2.3 / 1.3 / 0.7 / 0.2 | 0.8 / 0.8 / 0.4 / 0.4 | 0.3 / 0.3 / 0.3 / 0.1 |
| Lowest health after a wave, worst run | 1 | 3 | 5 |
| Down, of 100 | 1 | 1 | 0 |
| Finished | all | all | all |

Sideways it is the same within 1 s. In a run he throws 1.4 to 2.4 barrels and claps about 1.5 times, so everybody meets both.

**Whole level**, program: opening 7 s + city 71 to 85 s + ship 37 to 44 s + ends 10 s = about 2:05 to 2:25. People were guessed at about twice that in level one: **4 to 5 minutes, early win about 2:30.** The ship fight is 10 s shorter than in round one because the four pauses are gone. If it feels short: more thieves per wave, not more waves.

## 4. The fat pirate
All numbers are in table `FAT` of `code/chase.js`.

| | Clap | Barrel |
|---|---|---|
| When | hero nearer than 34 px | hero 84 to 150 px away |
| Warning | arms wide open 0.7 s, deep breath | lifts it over his head 0.8 s and holds it there until the hero is in range |
| What happens | both hands come together for 0.1 s, 42 px in front of him, 34 px high | flies 56 px in 0.36 s, then rolls at 150 px a second, 330 px far; 16 px high |
| Costs | **2 health**, pushed 34 px, dazed 0.3 s | **1 health** |
| Then | shakes his stinging hands 0.95 s: the moment to hit him | 1.5 s until the next |

Between 34 and 84 px he walks at the hero (46 px a second). While his men fight he stays behind them and throws. Nobody can run through him; one can jump over him.

**How late may a person react?** Measured with the real hero; ordinary people need 0.3 to 0.45 s.

| Answer | Latest |
|---|---|
| Clap: step back / jump / hit him first | 0.50 / 0.60 / 0.30 s after the arms open |
| Barrel from 145 px, standing: jump / hit it | 0.75 / 0.70 s after it leaves his hands |
| The same, running at him | 0.40 / 0.40 |
| Barrel from 90 px, standing / running at him | 0.35 / 0.15 |

The last one is short, but there the barrel has been over his head for at least 0.5 s. If people find it mean: raise `BARREL.from[0]` from 84 to 100.

**What one can do with the barrel**
| | |
|---|---|
| Sword | sends it back at 260 px a second. It fells every thief on its way, and **the pirate it meets has taken one of his three hits** |
| Jump | over it, easily: 16 px high, he jumps 60 |
| Flying blade, slam | bursts it |
| Hand | takes it while it rolls or lies, as with everything in level one; thrown, it counts as one hit. Not tried in the grey box |
| Let it roll past | it hits no thief: they know it and hop over it |

**What breaks him off**
- A blow while he opens his arms, in the first 0.4 s: no clap. In the last 0.3 s it counts, but the clap comes.
- A blow while he holds the barrel: it falls on his own head. This is the same hit, not an extra one.

**Exactly three hits**, whatever they are: sword, blade, slam, barrel, pot. After each he rolls back 104 px and lies on his back 0.8 s in all, and nothing counts in that time. So three quick strikes are never three hits.
1. **Hit 1:** scarf gone. He is furious and storms at the hero with open arms (80 px a second), plants his feet and claps 0.7 s after getting up. A blow counts but does not stop this one. Step back (until 0.35 s) or jump late (0.35 to 0.6 s).
2. **Hit 2:** belt gone. He is ashamed, runs off 150 px holding his trousers, and throws from there.
3. **Hit 3:** down.

This is how the drawings of `round2/people` show him. He lasts 4 to 6 s with programs.

## 5. Who builds what
Nobody starts before the user has chosen the looks. **Level one must stay the same to the last byte:** after every step `node build.cjs level1` gives the same file as before, and `level-test.cjs` passes.

**Step 0, join team, first and alone.** Small openings in the shared files, then everybody works side by side:
- `build.cjs`: `node build.cjs level2` writes `level-two.html` from a list of files and pictures of its own.
- `platform.js` (new): the only place that knows the machine. `save`/`load`, `startSound`, `touch`, `fullScreen`, `safeEdges`, `onSleep`. `main.js` calls only these. Start options come as an object, never from a browser address; a demo or a start at the ship is such an option.
- `main.js`, `view.js`, `render.js`, `sim.js`: one mark `[two]` each, switched by `LV.two`: step of the level after the monsters, own painter between world and hero, own camera wish, own end picture. No rules of level two in these files.

| Team | Writes only here | Gives | Needs |
|---|---|---|---|
| **People** | `src/people_art/`, `assets/people.*`, `src/game/people.js`, `people-view.js`, `people-sound.js`, `people-test.cjs`, `levels/people-test.js` | `addPeople(sim, list)`: beggar thief, real beggar, pot man, fat pirate with barrel, each with `state`, `hp`, `post`, `onOut`; pictures and sound of thief and shopkeeper | health and hit rules of `monsters.js` and `sim.js`, only read |
| **City** | `src/city_art/`, `assets/city.*`, `assets/palette-two.json`, `src/game/city.js`, `city-view.js`, `city-sound.js`, `city-test.cjs` | background layers, houses, and the things that react (awning, column, line, oil, kiln, rack, net, basin, stall, gate) as new kinds beside those of `things.js` | place list of `levels/level-two.js`, only read |
| **Chase and ship** | `src/game/levels/level-two.js`, `thief.js`, `thief-view.js`, `ship.js`, `ship-view.js`, `src/ship_art/`, `assets/ship.*`, `chase-test.cjs`, `players.cjs` | all places as data; the thief, opening, catches, gates, hiding; ship, heaps, waves, camera wish, both endings | simple stand-ins from the grey box until people and city are there |
| **Join** | the shared files above, `audio.js`, `page.html`, `level-two-game.cjs`, `level-two-test.cjs`, `docs/level-two.md` | everything together, tests in the browser, film, speed | all of it |

**Borders that save trouble**
- Places (x, y, who, when) stand only in `levels/level-two.js`. Art and rules read them.
- Colours: world 0 to 255 is the city's table, of which the ship may use a part agreed on first; hero 256 to 319, people 320 to 383.
- Talk between teams goes by events (`caught`, `shoved`, `gateshut`, `gateopen`, `wave`, `waveover`, `clapwarn`, `clap`, `barrelup`, `barrel`, `barrelback`, `toy`, `shipaway`). View and sound only listen.
- Rules: 120 steps a second, own dice, no clock, no screen width. The camera never changes what happens.
- Who needs a change in somebody else's file asks the join team; nobody edits it himself.
- What grows back after 8 s uses `LV.regrow` and `LV.oneway` as in level one.

**Order:** step 0, then people, city and chase side by side, then join. First thing to play: the chase with grey stand-ins. It decides whether the thief feels alive, before the fine pictures are done.

## 6. Weak points
- No person has played it. The early win and the time for people are guesses until then.
- The programmed good player gets the early win somewhat more often sideways (35) than upright (25). Much better than before, not yet equal.
- The reactive things are only poles that cost the thief a fixed time. Real columns and oil will hit less surely, so `TRIP2` must be set again.
- The heaps of cargo and the open waist deck are not in the drawn ship yet: her cargo and barrels stand there as decoration. Heap places: ship x 382 and 648, and both need a picture that tips over.
- The ship rocking, the falling sail and the swinging net of round one are still wanted, but not in the grey box.

## Files
`map.png`, both films. `code/street.js` all places, `code/chase.js` all rules, `code/players.js` the programs. `results-195.json`, `results-400.json` whole level; `ship-195.json`, `ship-400.json` ship; `duel.json` reaction times. In `code`: `bash all.sh` runs everything (about 15 min), `node duel.cjs`, `node ship.cjs 100`, `node back.cjs`, `bash tune.sh 100 '{"TRIP2":0.3}'` tries a change. In `map`: `python3 map.py`, `python3 shipfilm.py ../run1.json out.mp4 [upright]`.
