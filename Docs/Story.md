# The Drowned Grove: Story & Level 1 Design (proposal)

## 1. The story

**Tone:** quiet, eerie, sad, with a small hope at the end. There is no dialogue and no text. Everything is told through the places, the creatures and what the child finds.

### The world
The Grove was once a village of stilt houses built among huge old trees beside a lake. Its heart was the **Ember Tree**, a giant tree at the top of the falls. A fire kept burning in its hollow lit the whole valley.

One winter the fire went out. The lake rose with no warning and drowned the village, and the cold that came with the water never left. What remains of the people has turned into strange things:
- the **Netkeeper**, who still trawls the water for anything that moves
- the **Owl**, who watches the mire
- the **Dark**, the flood's grief, which hates light

### The child
**Wren** is a small child in a patched coat, carrying a tin lantern with a tiny ember inside: the last spark of the Ember Tree. Wren wakes alone in an upturned boat on the shore. No one explains anything.

### What Wren wants
Wren wants to carry the ember up through the drowned valley to the Ember Tree and relight it. Along the way, small things suggest Wren is following someone: a matching smaller lantern, a child's drawing on a wall, a little shoe in the mud.

### The ending (revealed in Chapter IV)
At the top, Wren finds the Ember Tree's hollow. Inside is a second child curled up asleep, holding a dead lantern: Wren's younger sibling, who went to relight the fire alone and never came back. Wren gives the ember to the sibling's lantern. The tree catches fire, the light floods the valley, and the water begins to fall. The last shot shows Wren's own lantern empty, and Wren fading softly into the light. Wren was the one who drowned, and stayed only to finish the journey.

### Chapter arc
| Chapter | Place | Threat | Story beat |
|---|---|---|---|
| I. The Drowned Shore | Shore, half-sunk stilt huts, the jetty | The **Netkeeper** | Wren wakes and learns to move, hide and push. Finds the first clue: a small shoe. |
| II. The Hollow Roots | Caves under the giant roots | The darkness itself (light puzzles) | Wren learns the lantern wakes moths and braziers. Finds the sibling's drawing. |
| III. The Owl's Mire | Swamp, the fallen log, branch arches | The **Owl** | Pure stealth. Wren sees what the villagers became. |
| IV. The Falling Dark | Cliffs and falls up to the Ember Tree | The **Dark** (chase) | Escape and climb, then the reveal and the ending. |

---

## 2. Level 1: "The Drowned Shore" (full design)

**Length:** about 8–10 minutes on a first play.
**Teaches:** walking, jumping, crouching and hiding, grabbing crates, levers, and that the water kills.

### Rooms
| # | Room | What happens | What it teaches |
|---|---|---|---|
| 1 | **The Upturned Boat** | Opens in black. A faint ember glow, then Wren crawls out from under a rotten rowboat. The camera slowly pulls back to reveal the flooded valley. | Walking |
| 2 | **The Mud Bank** | Mud, roots, tilted fence posts in the foreground. A small jump over a fallen trunk. A shoe lies in the mud (first clue). | Jumping |
| 3 | **The Net Hut** | A stilt hut leaning into the water. Inside, nets and fish traps hang from the ceiling and a lamp swings. Wren pushes a crate to climb into the attic window. | Crate + climbing |
| 4 | **The Netkeeper** | Through the attic window: a tall, thin hooded figure stands in the water on stilt legs, slowly sweeping a huge net. When its lantern-eye turns toward the shore, Wren must crouch behind barrels or in the reeds. Caught means dragged into the water and a restart. | Hiding (calm → warning → look) |
| 5 | **The Jetty Gate** | The jetty is chained shut. A lever is high on a rock, reached by pulling a crate off a hut porch. The gate creaks open loudly, and the Netkeeper turns. | Lever, plus a tense moment |
| 6 | **The Boat Escape** | Wren jumps into a little boat that drifts toward the cave mouth. The Netkeeper's net crashes into the water behind it twice. A short scripted escape. | Payoff |
| 7 | **The Cave Mouth** | The boat bumps onto stone. Wren walks into the dark, the lantern lighting moths on the walls. Fade out. | Chapter end |

### How the world looks (one 3D scene, no flat picture)
Instead of a flat painted backdrop, the whole scene is built in 3D depth layers so the ground runs into the background, like a diorama:

| Layer | Distance | Content |
|---|---|---|
| **Foreground** | Between the camera and Wren | Dark silhouettes passing close to the lens: reeds, fence posts, hanging nets, roots. Slightly out of focus. |
| **Play path** | Where Wren walks | Detailed mud, roots, planks, stones, puddles. |
| **Mid-ground** | 5–20 m behind | Stilt huts, rowboats, dead trees and the jetty, all real 3D. The ground continues back into shallow water. |
| **Background** | 20–150 m | Drowned forest silhouettes, a sunken church tower, and a distant stilt village with one faint light. |
| **Sky and fog** | Far | Sky dome, low clouds, thick layered fog that swallows the distance, and light shafts through the clouds. |

Lighting and camera:
- **Lighting:** cold blue-violet moonlight with warm pools from the lantern and hut lamps (the warm/cold contrast is the genre's look).
- **Camera:** side view, but it slowly drifts closer in tight places such as the hut, and pulls out wide for reveals like the Netkeeper and the valley.

The flat backdrop picture would be removed. The fog and the 3D layers replace it, so there are no crop problems on any screen.

---

## 3. What I would build (in order)
1. **Environment kit:**
   - stilt hut pieces, planks, posts, nets, barrels, a rowboat, dead trees, a church tower, and a fog-card material
   - all built from shapes and materials in the project; better meshes from Fab can replace them later
2. **Level 1 rebuilt** as the seven rooms above, with the layered 3D depth.
3. **The Netkeeper:** a new watcher creature (look cycle, crouch to hide, catch means restart), plus a scripted net strike for the boat escape.
4. **Story moments:** the waking intro, the shoe clue, the reveal of the valley, and the chapter end.
5. **Update `Docs/Levels.md`** with the new Level 1 solution.
