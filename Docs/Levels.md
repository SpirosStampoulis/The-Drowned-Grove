# The Drowned Grove — Level & Puzzle Guide

The game has four chapters. Each chapter is its own map, and you start it from the main menu (`L_MainMenu`) with **New Game**, **Continue** or **Chapters**. Finishing a chapter fades to the next one and unlocks it in the Chapters list. Touching a checkpoint saves your position, so **Continue** resumes from the last checkpoint you reached.

## Controls

| Key | Action |
|---|---|
| A / D (or ← / →) | Move left / right |
| W / S (or ↑ / ↓) | Move into / out of the scene (depth) |
| Space | Jump |
| Ctrl (or C) | Crouch (hide) |
| E | Grab / let go of a crate, pull a lever, light a brazier |
| Esc (P inside the editor) | Pause menu |

The game is 2.5D: you can walk a short way into and out of the scene, but the puzzles all work along the path.

A floating **E** appears above anything you can use when you are close enough.

## Puzzle pieces

| Piece | What it does |
|---|---|
| **Crate** | Stand next to it and press **E** to hold it, then walk to push or pull it. Press **E** again to let go. You move slowly while holding it. It falls off edges and stops at walls. The crate is 80 tall, so it works as a step for 160-tall ledges. |
| **Lever** | Press **E** next to it. It powers the gate or platform it is linked to. Most levers are one-shot. |
| **Pressure plate** | Powered only while something stands on it (the kid or a crate). |
| **Brazier** | Press **E** to light it with the lantern. It stays lit and powers its link. |
| **Gate** | A dark slab that slides up and out of the way when powered. Some gates need two inputs. |
| **Moth platform** | Invisible until powered. Then it glows and becomes solid ground. |
| **Reeds** | Crouch (**Ctrl**) inside a clump of reeds to be hidden from the Netkeeper (Chapter I). Chapter III has four thick clumps along the log. |
| **The Dark** | A black shape that rises and chases you. If it touches you, you go back to the last checkpoint. |

---

## Chapter I — The Drowned Shore (`L_Ch1_Shore`)

**Story:** Wren wakes under an upturned boat on a drowned shore at night, holding the last ember in a lantern. A little red shoe in the mud is the first sign of the younger sibling. A stilt village stands in the lake, and the Netkeeper wades between the huts, trawling the water with its net. Wren has to slip past it to reach the boat. Full story: `Docs/Story.md`.

**Goal:** get past the Netkeeper, open the jetty gate and ride the boat to the cave mouth.

**Layout (left to right):**
1. **The upturned boat:** the start point. The chapter opens in black; the ember glow fades in close on Wren, then the camera slowly pulls back and up to show the drowned valley before settling into the normal view (about 14 seconds, `IntroReveal` actor, `BP_IntroReveal`). You can already move during it. It only plays when you start at the beginning, not from a checkpoint.
2. **The mud bank:** a fallen trunk to jump over, with the red shoe beside it.
3. **The net hut:** a crate outside, and a raised hut floor (160 tall) you can only reach by climbing the crate. Checkpoint just past the hut.
4. **The Netkeeper's reach:** three reed clumps along the open beach, with barrels to the side. The Netkeeper stands in the water behind.
5. **The step rock and the ledge:** a lever on top of the ledge.
6. **The jetty gate and the boat.**

**The Netkeeper:**
- It repeats a 7.5-second cycle.
- **Calm:** it faces away and trawls the water. Its eye is dim.
- **Warning:** at about 4 seconds it starts turning and its eye brightens.
- **Looking:** for the last 2.7 seconds it faces the shore with a green beam.
- If it is looking and you are anywhere between the hut and the ledge (x −1720 to −450) and **not crouched inside reeds**, it catches you and you go back to the checkpoint.

**Solution:**
1. Walk right from the boat and jump the fallen trunk. The red shoe is lying next to it.
2. Stand on the right side of the crate, press **E** to grab it and walk **right** until it stops against the hut skirt. Press **E** to let go.
3. Jump onto the crate, then up onto the hut floor. Walk through the hut and drop off its right side. You pass the checkpoint.
4. Wait at the edge until the Netkeeper's eye goes dim and it turns away.
5. Run to the first reed clump. When the eye brightens, hold **Ctrl** to crouch inside the reeds and stay down until it turns away again.
6. Repeat for the second and third clumps.
7. From the third clump, as soon as it turns away, jump onto the step rock, then onto the ledge, and press **E** at the lever. You have about 4 seconds before it looks again, so don't stop.
8. The jetty gate slides up. Drop down, walk right through the gate and onto the boat. It carries you across the water. On the way the Netkeeper's net crashes into the water beside the boat twice (a scripted scare, it cannot catch you): the boat rocks, spray and foam go up. Tuning is on the `NetStrike` actor (`BP_NetStrike`): `Strike1/2` (boat travel when each net falls), `Behind1/2` and `Side1/2` (where it lands relative to the boat). Graph source: `Tools/bp_netstrike.dsl`.
9. Step off at the cave mouth and walk into the dark. The chapter ends there.

---

## Chapter II — The Hollow Roots (`L_Ch2_Hollow`)

**Setting:** a cave under the roots of the grove, lit by mushrooms and moths.
**Goal:** get through the root gate, cross the pit, and get past the heavy door.

### Part 1: the two braziers
1. Walk right to the first brazier, an iron bowl on a stand. Press **E** to light it.
2. Three glowing moth platforms appear, rising like stairs to the right. The highest one is a wide shelf with a second brazier on it.
3. Jump up the platforms to the shelf. Light the second brazier with **E**.
4. The root gate on the right needs **both** braziers lit. It slides open.

### Part 2: the pit
5. Past the gate is a deep pit. Jump across on the giant mushroom caps. Falling sends you back to the checkpoint.

### Part 3: the crate and the plate
6. On the far side there is a crate, and further right a stone pressure plate. Past the plate is a heavy door.
7. The door is open only while something stands on the plate. If you stand on it yourself, the door closes as soon as you step off.
8. Stand on the crate's left side, press **E**, and push it right until it sits on the plate. The plate lights up and the door rises. Press **E** to let go.
9. Walk through the door and continue right to finish the chapter.

---

## Chapter III — The Owl's Mire (`L_Ch3_Mire`)

**Setting:** a swamp crossed by a long fallen log, under a twisted branch arch. A great owl watches from a dead tree behind it; it is scenery only and can no longer catch you (`Lethal` is off on the Owl). Four thick clumps of reeds grow along the log; crouch (**Ctrl**) in one to hide.
**Goal:** open the exit gate. It needs **two** things at once: the lever pulled, and the crate resting on the pressure plate.

**Pieces:**
- **Mossy stump** (x 7400, top at 160) at the start, with the **lever** on top. Too high to jump onto from the log.
- **Crate** (x 7950) on the log.
- **Pressure plate** (x 9650) and the **gate** (x 9950, `Required` 2).

**Solution:**
1. Grab the crate (**E**) and pull it left until it stops against the stump.
2. Let go, jump onto the crate, then onto the stump.
3. Pull the lever (**E**).
4. Jump down, grab the crate again and take it right along the log.
5. Leave it on the round plate. With the lever already pulled, the gate rises.
6. Walk through the gate to finish the chapter.

The layout is built by `Tools/build_ch3_mire.py` (run it twice); run it after any `build_chapters.py` rebuild.

---

## Chapter IV — The Falling Dark (`L_Ch4_Falls`)

**Setting:** cliff ledges beside a waterfall, with a chasm in the middle and the light at the end.
**Goal:** cross the chasm and outrun the Dark to the light.

**Solution:**
1. Walk right to the edge of the chasm. A rope hangs from a branch, swinging.
2. Jump toward the rope as it swings toward you. Touching its tip grabs it automatically.
3. Press **Space** to let go when it swings over the far ledge.
4. Shortly after you land, **the Dark rises behind you** and starts chasing. It is slightly slower than you, so don't stop.
5. Ahead is a closed gate with a lever just before it. Pull the lever with **E** without stopping for long; the gate opens quickly.
6. Run through the gate toward the glowing orb. Reaching the light ends the game: the screen fades out and the credits roll over the main-menu scene. When they finish (or you press **Esc**, **Space** or **Enter**), the main menu appears.

If the Dark catches you, you restart at the last checkpoint and the Dark resets.

---

## For level designers

- `Tools/build_chapters.py` rebuilds all four chapter maps from `L_DrownedGrove`. It sets each map's x-range, start point and puzzle actors, including their links (`Target`, `Next`, `Required`).
- Puzzle Blueprints are in `Content/DrownedGrove/Blueprints/Puzzle`. Per-placement settings are editable in each actor's Details panel:
  - `BP_Mechanism`:
    - `Mode`: 0 = sliding gate, 1 = moth platform.
    - `Required`: how many inputs are needed.
    - `Next`: chains a signal to another mechanism.
    - `OpenOffset`, `Speed`, `GlowMax`.
  - `BP_Lever`: `Target`, `OneShot`.
  - `BP_PressurePlate` / `BP_Brazier`: `Target`.
  - `BP_Chaser`: `ActivateX`, `StopX`, `Speed`.
  - `BP_Crate`: `DebugPressE` is a testing switch. Ticking it during Play acts like pressing E once.
  - `BP_LanternKid`: `DebugCrouch` is a testing switch. Ticking it during Play keeps the kid crouched.
