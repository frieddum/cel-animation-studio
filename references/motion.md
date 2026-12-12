# Motion, drawings, and overlaps

## Before you finish the first pose

Make a model sheet. Record the character's height, proportions, colors, clothes, dominant hand, and how many fingers you draw in this style. Include front, profile, and back views. Add poses for sitting down, picking something up, letting go, and the strongest emotion in the scene. Check the silhouettes at phone size. Set the line weight and light direction. If the appeal depends on the original drawing, use replacement drawings of the same hand.

For each frame, decide what stays in the base image. Move the part that changes onto its own transparent cel and restore the artwork it used to cover. Remove the old hand, cuff, sleeve, shadow, stray fingertips, original prop, and reflection from the base. Hide the moving arm and inspect what's left. Any arm still attached to that shoulder will become an extra arm in the composite.

Check RGBA artwork against white, black, and a checkerboard. Keep the same canvas size and registration point for replacement eyelids and mouths. For a cropped sprite, save the original offset and local pivot. Move the mask with its drawing. A separate mask for a table or doorway stays with the set. If the grain belongs to the paper, keep it fixed to that surface.

## Make the character move

1. Break the action into key poses. Start with the decision, then anticipation, contact, the extreme, the settle, and a new stable pose. Imagine the camera locked off. The audience should still be able to tell what the character did.
2. Let the eyes find the target first. The head, rib cage, and pelvis turn a little later. To convey weight, shift the center of mass over the supporting leg and let the knee take the load. A pom-pom, ears, a hem, or a strap will follow through and settle at different times.
3. Match the timing to the style. At 24 fps, hold some drawings for two frames and draw a fast touch on every frame. Vary the spacing between successive poses. A falling object starts slowly and covers more distance per frame as it approaches impact. Make each bounce lower and shorter. Avoid slowing the fall just above the floor.
4. Place a blink at a change of thought. For a sudden awakening, lift the eyelid a little, then open the eyes wider than their final pose. To show embarrassment, let the gaze drift away and stop the hands mid-gesture. Keep one small detail alive during a pause. Giving every body part a steady sine wave makes the whole character bob.
5. For a step, draw heel contact, weight acceptance, the other leg passing, the rise, and the next contact. Keep the planted foot fixed in world coordinates. Roll off the toe at lift-off. Check the shadow and the opposing arm swing. For a quadruped, mark the support phase of each paw separately.

## Draw an arm that bends

Place the shoulder under the clothes and draw enough overlap at the joint. Measure the upper arm and forearm on the model sheet. For a standard arm, use `elbow(shoulder, wrist, upper, lower, side)` from `stage.py`. It finds the intersection of two circles. Keep the bend on the same side throughout the gesture. Track the rotation and prevent the elbow from flipping when the arm straightens. If the target is out of reach, lean the torso forward or take a step. Draw a separate foreshortened pose for motion toward the camera.

Draw the outer and inner contours separately. Give the upper arm volume, soften the elbow, and taper toward the wrist. Set the cuff across the forearm and let the hand overlap it. Use a short line for the inner elbow crease. Remove the double seam at the joint. A single thick, angular stroke produces a rubber tube with a spike at the bend. Compare the hand's texture and color with the face. Use the thumb to tell the left palm from the right.

**Example grip at 24 fps.** Use frames 0–4 for the glance, 5–9 for a brief pullback, and 10–16 for an arcing reach with the fingers opening. Make contact on 17. Close the fingers and take the weight on 18–20. Carry the object on 21–32 and let it rest on the table on 33. Open the grip on 34–36 and withdraw the empty hand on 37–46. Adjust the timing for the object's weight. From frame 18 through 33, drive the prop from the grip or the wrist from the handle. Compute the second point from its local offset, accounting for rotation. Check the drawn contours for contact even when the coordinates agree.

## Decide what goes in front

Write the layer order from back to front for each phase. A single stacking order rarely works for an entire scene.

| Situation | Layer order and transition | What to check |
|---|---|---|
| Bag handle | Palm behind → handle → fingers in front | Handle pixels lie behind the fingers. The bag follows the grip until release |
| Lowering a prop into a jar | Back half of the rim → prop → front wall and rim | The prop enters through the opening, its bottom stays inside the jar, and it disappears on the right frame |
| Handoff | Giver leads → brief shared contact → receiver leads | There is one prop. The second hand has its own grip point. The prop stays in place at the transfer |
| Table and plate | Chair → pelvis and legs → front edge of the table → plate → hand above it | The sleeve remains visible and the knees stay below the tabletop |
| Hand near a face | Far shoulder behind the head, near hand in front of the cheek, bangs placed as intended | Check the eye, thumb, shoulder attachment, and contact with the prop separately |
| Moving behind a counter | The character passes behind the counter mask. On the way out, the hand may come around the edge | Change depth under natural cover. Keep the rest of the character in the correct stacking order |

Inspect the frames immediately before, during, and after each depth change. For opaque objects, place probes along the edge and inside the silhouette. For glass, use a separate mask to judge color, reflections, and how much shows through. Opaque-pixel checks can't simulate the optics of glass.
