# The Drowned Grove

A short, wordless 2.5D puzzle-platformer made in **Unreal Engine 5.8**.

A child with a small ember lantern crosses a drowned village to relight the Ember Tree at the top of the falls. On the way they slip past the Netkeeper, the Owl and the Dark. There is no dialogue: the places and creatures tell the story.

## Getting started

1. Install **Unreal Engine 5.8** and **Git LFS** (`git lfs install`).
2. Clone the repository. LFS downloads the `.uasset`, `.umap`, audio and image files.
3. Download the third-party asset packs listed below from **Fab** into `Content/`. They are not in the repository.
4. Open `DrownedGrove.uproject`.

### Third-party packs (not in git)

These are ignored in `.gitignore`. They are about 5 GB, and some licences don't allow redistribution. Add them to the project from Fab (Unreal's asset store), under the same folder names:

| Folder | What it is |
|---|---|
| `Content/Fab/Megascans/3D/` | Megascans props: driftwood, mossy embankment, log and stump, wooden beam, bucket, crate, door, barrel, stake, tree debris |
| `Content/Megaplant_Library/` | Animated bulrush, black alder and dead pine |
| `Content/RockSample/` | Rocks |
| `Content/Into_Insanity_Vol_1/` | Music |
| `Content/Essential_Ambience_SK/` | Ambience sounds (Personal licence) |

Without them the maps still open, but those meshes and sounds will be missing.

## Playing

- The game starts at the main menu (`L_MainMenu`), with **New Game**, **Continue** and **Chapters**.
- Finishing Chapter IV rolls the credits (`WBP_Credits`, started by the `CreditsRunner` actor in `L_MainMenu`), then shows the main menu.
- In the editor, **Play** runs the level that is open. Open `Content/DrownedGrove/Maps/L_MainMenu` to start at the menu, or open a chapter map to test that chapter directly.

| Key | Action |
|---|---|
| A / D (← / →) | Move |
| W / S (↑ / ↓) | Step into / out of the scene |
| Space | Jump |
| Ctrl (or C) | Crouch / hide in reeds |
| E | Grab or let go of a crate, pull a lever, light a brazier |
| Esc (P in the editor) | Pause |

### Chapters

| # | Map | Setting |
|---|---|---|
| I | `L_Ch1_Shore` | The drowned shore: the Netkeeper, the hut crate and the boat escape |
| II | `L_Ch2_Hollow` | The hollow roots: braziers, moth platforms, the mushroom pit, crate and plate |
| III | `L_Ch3_Mire` | The owl's mire: a crate, a stump lever and a plate open the gate |
| IV | `L_Ch4_Falls` | The falls: the chasm swing and the light |

You unlock a chapter by finishing the one before it. Checkpoints save your progress for **Continue**.

## Project layout

```
Content/DrownedGrove/
  Blueprints/        kid (BP_LanternKid), game mode, menu, story actors (BP_IntroReveal, BP_NetStrike, ...)
  Blueprints/Puzzle/ crate, lever, pressure plate, brazier, mechanism (gate / moth platform), checkpoint, kill zone
  Maps/              L_MainMenu, L_Ch1..L_Ch4, L_DrownedGrove (original all-in-one prototype)
  Materials/         project materials and instances
Docs/
  Levels.md          puzzle pieces and a step-by-step solution for every chapter
  Story.md           the story and the Chapter I design
Tools/               editor Python scripts and Blueprint graph sources (see below)
Audio/               source audio (menu music)
```

## Tools

The Python scripts in `Tools/` rebuild or dress the levels. Run them in the editor through the Unreal MCP `execute_tool_script` tool.

| Script | What it does |
|---|---|
| `build_chapters.py` | Builds the four chapter maps from `L_DrownedGrove`: x-ranges, start points, puzzle actors and their links |
| `build_ch1_shore.py`, `build_banks.py` | Chapter I layout and banks |
| `build_ch3_mire.py` | Chapter III puzzle (stump, lever, crate, plate, gate) and the thick reed clumps. Run it twice, after `build_chapters.py` |
| `dress_ground.py`, `dress_ground_cleanup.py` | Ground dressing: grass, moss, pebbles, roots |
| `atmosphere.py` | "One place" look: height + volumetric fog matched to the ground, clouds off, dimmer sky, colour grade. Values in `LOOK`; run with a chapter map open (per-chapter values in `CHAPTERS`; applied to Chapters I and II) |
| `dress_props.py` | Megascans props in Chapter I, the mossy log and the crate model. Upright props get collision. |
| `bp_netstrike.dsl`, `bp_introreveal.dsl` | Blueprint graph sources for the boat-escape net strikes and the opening camera reveal |

To edit a `.dsl` graph:
1. Copy it to `Saved/<name>.txt`.
2. Read it with `AssetTools.read_file`.
3. Pass it to `BlueprintTools.write_graph_dsl`.
