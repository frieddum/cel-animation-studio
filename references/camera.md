# Camera and editing

Each shot answers a question for the audience. First decide what detail needs to register and when. Then choose the shot size, camera height, foreground elements, and how to cut to the next shot.

## A five-shot short

This is the edit of `assets/short.py` at 24 fps. The table includes the last frame of each shot. In the code, each interval ends at the first frame of the next shot.

| Frames | What the audience sees | Why this angle works | When to cut |
|---|---|---|---|
| 0–29 | The alarm clock jumps | We see and hear what's causing the disturbance | The audience is waiting to see who wakes up |
| 30–57 | The owl's eyes | The eyelid and the glance echo the next ring | The owl has spotted the target on the right |
| 58–103 | The owl, clock, and jar | One wide shot shows the clock leaving the table and establishes the distance to the jar | The clock has passed the top of its arc |
| 104–127 | The grip, clock face, and rim of the jar | The closer shot carries the downward motion through the cut. We see the release and the clock disappear | The wing is almost out of frame and the clock is hidden |
| 128–191 | The familiar composition returns | The owl and jar are back in the same frame so we can compare them with the earlier shot | Hold long enough for the new reaction to register |

Try removing the insert of the jar rim. Put it back if viewers aren't sure where the clock went. When the silhouette tells the whole story, a long uninterrupted take can be funnier.

## Before you animate

1. Sketch a quick overhead view. Mark characters A and B, the prop, direction of travel, the near edge of the table, the light source, and the cameras. Match opposing eyelines in dialogue. If you deliberately cross the line of action, show the crossing in motion, use a neutral angle, or reestablish the geography.
2. Define world coordinates once. For a flat shot, use `screen = (world - center) * zoom + viewport/2`. Apply the same transform to the artwork, grip point, shadow, and mask. Check that you haven't transformed an already registered layer twice. For depth, separate the distant window, the characters, and the near frame. Keep the hand and the prop it holds on the same depth plane.
3. Check the horizon and scale. Feet meet the floor, a seated character's pelvis rests on the seat, and an elbow touches the tabletop. Compare standing and seated eye levels. For a new angle, redraw the head turn, the edges of the furniture, and the opening of the cup. Stretching a drawing distorts perspective.
4. At each cut, note screen position, direction of movement, phase of the step, which hand is in use, the state of the prop, lighting, and the viewer's point of attention. Line up the last three frames of one shot with the first three of the next. When cutting on impact, show the hit only once.
5. For a moving camera, choose a starting position, a reason to move, and the moments to start and stop. A character might exit to the right while the camera lingers on a glove left behind. Avoid a continuous push toward a talking mouth. A pause works best when the audience gets time to spot the change.

## Setups for other scenes

- **Two people talking.** Start with a brief two-shot. In the over-the-shoulder view, keep the near character's silhouette soft at the edge of frame. Let the question begin before cutting to the listener. When the listener hides a key, stay on them through part of the answer. Check that the foreground shoulder leaves the fingers visible.
- **Passing something across a table.** Place the prop between two profiles. Cut in close to show both grips. Once the prop changes hands, show the giver's empty hand. An insert can hide a tricky pose change only if the action matches on both sides of the cut.
- **A chase.** Establish the direction once. Alternate long side views with brief details of contact. Before a reversal, show the obstacle and the slowdown. At the turn, change the direction of the torso before the character accelerates.
- **An ominous pause.** Return to exactly the same locked-off angle. Keep the light, grain, and geometry identical. Replace one object. Hold the background steady as the character in the foreground begins to turn.
- **Portrait video.** Stagger the characters in depth or split the action across two shots. Leave room for app controls and captions. On a small screen, check the eyes, fingers, end of the arc, edge of the prop, and final clue. Fill spare space with scenery if useful. A center crop often cuts one of the speakers out of frame.

Use this row as a starting point for a shot list.

```text
Shot | frames [in, out) | what we learn | who looks where | pose before → after
center and scale | foreground layer | who holds the prop | sound | frames to check | cut
```
