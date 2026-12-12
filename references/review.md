# Review, sound, and delivery

## When to look for errors

Check the silhouettes before final linework. Once the layers are ready, test the most difficult grip and turn. Judge pacing in the rough cut. In the final render, inspect every frame around tricky moments. After encoding, open the resulting file again. Check complex contacts in both the master and the phone version.

Keep a short log. A useful entry might read, “Shot handoff, frames 72–78. The bag hangs in midair at 75 because the handle and wrist follow different paths. Attached the bag to the grip and reviewed frames 70–81 and the next shot.” Close the issue only after checking the fix.

## What the working files show

- `qa/board.jpg` shows the first, middle, and last frame of each shot before encoding. View it at thumbnail size. Can you tell how far apart the characters are, where they're looking, and how the shots differ?
- `qa/event-*.jpg` shows consecutive frames around each marked event in the finished video. Mark cuts, handoffs, extreme joint angles, mask crossings, title entrances, and tricky speech poses. For longer intervals, make additional strips with `--strip`.
- `exposure.json` records the frame number, shot, layer order, registered parts, and checks performed. When you use `--cels`, it also points to the transparent cels in `cels/`. Investigate a questionable frame with `scripts/replay.py` and compare it with `cache/000082.png` at 100% zoom for frame 82.
- `qa/report.json` lists the frame count, frame rate, dimensions, duration, audio codec, and loudness measurements. The exporter checks decoding, the expected tracks, pixel format, and audio duration. Inspect fades, missing transitions, and the first and last frames separately. A failed build can leave an earlier film in the output folder.

## Build checks into every scene

```python
# Draw the layers first, then set the expected order and probe points in screen pixels.
st.order("palm", "handle", "fingers")
if 18 <= st.n <= 33:
    st.contact("hold", grip_xy, handle_xy, 1.5)
    st.probe(grip_xy, "fingers", "handle")
    st.bounds("fingers", (0, 0, *st.size), min_area=30)
```

`order` checks the layer sequence. `contact` measures the gap between two points in the same coordinate system. `probe` checks which layer is visible on top at a specific point and whether a specified drawing is underneath. A pixel counts when its alpha is at least 128. Other layers can sit between the two. `bounds` checks the part of the drawing already on the canvas using an alpha threshold of 96. To detect clipping, also check the source drawing's outermost points before cropping. These checks can't recognize anatomy in a finished image. Reusing a `part` ID catches duplicates by name, but it won't catch an old arm still painted into the background.

| Symptom | Where to look | How to fix it |
|---|---|---|
| Three arms or two phones | Hide the moving layer and check the base image, reflections, and adjacent pose | Clean up the original pose and shadow. Keep one copy of the prop |
| An arm grows out of the hair | Find the attachment point in the first and last poses of the gesture | Separate the far shoulder, hair, near forearm, and hand. Change the stacking order during the turn |
| A hand comes loose or a sleeve stretches | Compare the shoulder, elbow, wrist, cuff angle, and bone lengths | Move the torso. Draw a replacement pose for strong foreshortening. Check the parent transform |
| Fingers pass through a handle | Find the first incorrect pixel between the approach and the grip | Separate the palm and fingers. Probe several points on both sides of the outline |
| A ghost of the old pose or a white fringe | Inspect the alpha channel and the underlying color separately against two backgrounds | Restore the background, clean up the mask, and check that alpha isn't applied twice |
| A table looks transparent or swallows the hands | Inspect the front-edge mask in camera coordinates | Mask only the hidden parts. Keep the tabletop and hand on separate layers |
| Hair jumps when the character speaks | Compare the open-mouth drawing with the base using a difference overlay | Keep the canvas fixed. Replace only the mouth area and check it with `outside_diff` |
| The camera jerks or a frame turns black | Compare a direct render of that frame with a sequential render | Remove double scaling and leftover pixels from the previous frame. Fix the random seed and wait for assets to load |
| The first frame after a cut flashes | Check the frames on both sides of the cut and the source PNG numbers | Fix the frame range and remove any repeated intro or leftover frames from an older build |
| The joke disappears in portrait | Watch at phone size with app controls covering the bottom and right edges | Reframe the shot, stagger the action in depth, or add an insert |

## Voice and timing

1. Make a cue sheet with columns for speaker, line, file, start, end, reaction, and pronunciation. Record a scratch read before animating. Listen for names, stress, whispers, and the final syllable. For another language, measure the new line lengths and adjust the pauses. Avoid speeding up every line by the same amount.
2. Load each voice separately. For a rough lip-sync pass, run `mouth_levels(voice,48000,FPS,frames)` from `stage` on the mono audio returned by `s.read`. Index from the start of the line and close the mouth outside it. Levels 0–3 give a rough opening size. Set specific mouth shapes by hand. Close the lips for M, B, and P, round them for O and OO, and bring the upper teeth to the lower lip for F and V. Keep music, other voices, and background TV noise out of the analysis.
3. Keep dialogue, ambience, prop sounds, and music in separate source files. Lay room tone under cuts when the scene calls for it. Soften clip edges and listen for clicks. Sync each accent to the actual impact. Leave room for silence before the payoff. The owl demo uses synthesized sounds throughout.
4. When possible, listen to the encoded file on headphones and a small speaker. Compare speech clarity with and without music. Check integrated loudness and true peak after AAC encoding. Leave headroom to avoid clipping. In a short gag with a pause, check individual sounds as well as overall loudness. Record what you actually heard.
5. Check subtitles against the spoken lines and pauses. Make sure the text doesn't give anything away early or obscure a key detail. Check the font, line breaks, final caption, and presence of the subtitle track in the finished file.

## Make a smaller copy to share

For a landscape master wider than 854 pixels, use the commands below to make a smaller copy. The command keeps smaller originals at their existing size. For portrait video, change the width constraint to `scale=-2:'min(854,ih)'`. The resulting file contains video and audio. To retain an optional subtitle track, add `-map 0:s? -c:s copy`. Check the file size and make sure fine lines remain legible.

```sh
ffmpeg -n -i build/wide/film.mp4 -map 0:v:0 -map 0:a:0 -vf "scale='min(854,iw)':-2:flags=lanczos" -c:v libx264 -crf 22 -pix_fmt yuv420p -c:a aac -b:a 112k -movflags +faststart build/share.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of json build/share.mp4
ffmpeg -v error -xerror -i build/share.mp4 -f null -
```

Keep the source files, build commands, and verified master. Record which versions of the scene, artwork, and audio you used so the release can be reproduced. Keep personal material, drafts, and other people's assets out of shared repositories.
