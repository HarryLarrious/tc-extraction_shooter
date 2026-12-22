# Last Lift

An extraction shooter for DiamondFire, written in
[Terracotta](https://github.com/Owlfroggy/terracotta) (1.0.0-beta). Machines own
the surface. You live in the Cistern, forty metres under it. Take the lift up,
fill your bag, call a lift back down, and be in the cage when it leaves. Die and
what you carried stays up there.

![A raid](docs/img/lake.png)
![The Cistern](docs/img/cistern.png)

## Playing

| Key | What |
| --- | --- |
| Right click (hold) | Fire; use what is in hand; search a container; press a lift's console |
| Left click | Aim down sights |
| F, Q | Reload; drop what is in hand |
| Sneak | Steadier, quieter, harder to see |

In the hub, walk up to a counter and click, wherever you look: stores, lockers,
workshop, contracts, the lift in the middle. The range is to the north. Nobody can be
hurt down here, and anyone without a gun is handed the standard kit: a Wasp, a Rook, 90
rounds, bandages, a shield cell and a scrap plate. It sells for nothing. A raid lasts 20 minutes on your own
clock. Lifts are the green marks on the compass. Calling one takes 28 seconds and
a siren that every machine nearby hears.

## The machines

![The machines](docs/img/machines.png)

| | |
| --- | --- |
| Skitter | Rushes, circles, leaps |
| Howler | Keeps back and screams: everything in earshot comes, and one more |
| Harrier | Circles overhead and fires in bursts. The fans are its weak spot |
| Warden | Plated, two rail guns. Its core glows at the back |
| Bastion | The same idea the size of a house, with rockets. At The Kneeling One |

Nothing about them is keyframed. Feet stay planted in the world and swing when the
body has moved on; each leg is solved from hip to foot; hulls ride on their feet,
so they lean on slopes, sink on landing and flinch when hit (`src/robots/rig.tc`).

## The surface

![The canyon](docs/img/canyon.png)

All 1001 x 1001 blocks come from a seed: every column's height is worked out from
layered noise, with rivers, dunes, stepped mesas, craters and a mountain rim. Nine
kinds of landmark, 19 places in all, stand on levelled ground joined by roads
(`src/world/`). The hub is below the lowest block a world can touch, so a new
surface never reaches it.

A new world takes a while on purpose. The builder times real server ticks and
backs off when they run late, because the node is shared with other plots.

## Sound

Every clip in the pack is synthesized (`tools/gen_audio.py`), no samples. Footsteps are
the game's own, set lower and quieter. Each gun is rendered as
heard close, under a roof, at middle distance, far off and through a wall, and every
listener gets the right one for where they stand, late by the time sound takes to
reach them (`src/audio/audio.tc`).

## Your own hands

Guns are loaded crossbows, so others see them held in both hands. In first person the
arms are yours: the model carries two player heads with your skin, and
`shaders/core/entity` stretches them into arms.

## Layout

| Path | What |
| --- | --- |
| `src/world` | Terrain, planning, building |
| `src/robots` | Rigs and behaviour |
| `src/combat` | Guns, damage, grenades |
| `src/raid` | Raids, lifts, loot, weather, supply drops |
| `src/hub` | Menus, trader, bench, contracts |
| `src/player`, `src/audio`, `src/core` | Bag, HUD, events; sound; shared state and commands |
| `src/generated` | Written by `tools/`; don't edit |
| `builds` | Landmarks and hub, as tc-builder scripts |
| `pack`, `tools` | The resource pack and everything that generates it |

## Changing things

```bash
python3 tools/gen_guns.py        # guns and their numbers      -> build/guns.png
python3 tools/gen_robots.py      # machines and their numbers  -> build/robots.png
python3 tools/gen_items.py       # loot                        -> build/items.png
python3 tools/gen_ui.py          # HUD, menus, post effects
python3 tools/gen_audio.py       # every sound
python3 tools/balance.py         # do fights and raids come out as meant? run after changing numbers
python3 tools/preview_world.py 7 # a map of a world, without the game
~/Projects/mcp_servers/tc-builder/.venv/bin/python tools/gen_builds.py  # landmarks
python3 tools/build_pack.py --publish   # check, zip, push to pack-dist, update the address
python3 tools/send.py            # put what changed on the plot
```

The generators need numpy, scipy, Pillow, ffmpeg and glslc.

## Builder commands

| Command | What |
| --- | --- |
| `@hubbuild` | Build the Cistern (once per plot, and after changing `builds/hub.py`) |
| `@gen [seed] [clean]` | Make a new surface; `clean` also sweeps the sky. `@halt` stops it |
| `@state` | Progress, and how the server's ticks are doing |
| `@go KIND`, `@tp X Y Z` | Look around |
| `@raid`, `@bot KIND`, `@strike` | Go up; spawn a machine; break the nearest |
| `@give ID [n]`, `@coins N`, `@sky KIND` | Things, money, and day, dusk, night or storm |

`src/core/commands.tc` lists the rest.
