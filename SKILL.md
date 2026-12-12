---
name: cel-animation-studio
description: "Create cartoons in code from the first idea to a verified MP4. Use for hand-drawn 2D and cel animation, adapting original comics, animated series, visual gags, storyboarding, shot design, camera placement, rigging, fixing hand poses and layer order, voice work, portrait shorts, animation QA, and rendering."
---

# Direct and render a cartoon

When someone asks for a cartoon, deliver a video with sound, editable source files, and a way to reproduce the render. A concept note, script, illustrations, and animatic are intermediate steps. If the creator requests just one step or asks to approve a stage, stop there. Speak the creator's language. A beginner can describe a character and a situation in their own words. Handle the technical work yourself.

## Find the source material

1. Check the project folder for instructions, the last approved version, drawings, and audio. Distinguish established story details from experiments. Look for an existing script and preserve the originals. For an adaptation, check panel order, page turns, what each character knows, and when the audience first sees the payoff. Never invent missing source material.
2. Write a brief for the film in the working folder. Record the character's goal, the obstacle, what changes at the end, the tone, running time, language, format, and practical constraints. For a new test with no other direction, use one character, one location, and a complete action lasting 6–12 seconds. For an episode, keep the requested scope.
3. Check the available tools. In an existing project, keep its engine, artwork, formats, and commands. For a new project, you can use the bundled local renderer. Paths below are relative to the skill root. Save scenes and builds in the creator's project. Pass absolute paths when running commands from another directory. Review the code before running it. Get the appropriate permission before using cloud services, spending money, or publishing.

## Stage the scene and direct the performance

- Read the [story guide](references/story.md) for advice on the plot and visual style. For comedy, find three different ways to land the joke. Pick the one that reads most clearly in action and see if it works without explanation. For drama, choose a behavior that betrays what the character is hiding.
- Make a [shot plan](references/camera.md). Decide when the audience should catch on, where the line of action runs, where the character looks, and how close to put the camera. Draw the first frame, the riskiest frame, and the last frame. Establish the space before complex physical contact. Check that the staging doesn't give away the twist. For a long episode, cut a rough version to the dialogue timings before finishing the artwork.
- Build the character, background, and props. Read the [motion and layering guide](references/motion.md). Save a model sheet, key poses, replacement drawings, and a map of what overlaps. For each shot, decide what moves, what stays fixed, and what passes in front. Test the hardest action at final scale. Fix it before reusing it.
- Stage the eyeline, weight shift, action, follow-through, and reaction. Draw new poses for turns and tricky grips. Time dialogue and pauses to the actual recording. For a new commission, create original artwork, action, edits, and sound. Use the bundled owl only as a demo or when requested.

## Build the film

Read the [build guide](references/build.md). A fresh environment needs Python 3.10 or later, Pillow, NumPy, FFmpeg with libx264, and ffprobe. Install the Python dependencies from `requirements.txt` in the project environment. If the setup is unfamiliar, test the demo first. If the project has its own engine, adapt the checks to that engine.

```sh
python scripts/studio.py --init work/film.py
```

Rewrite the working copy for the brief. Keep `SHOTS`, `EVENTS`, the artwork, both camera setups if needed, and `sound` in sync. The example frame numbers refer to the demo. Choose frame numbers that matter in your own scene.

```sh
python scripts/studio.py work/film.py --out build/test --still 82
python scripts/studio.py work/film.py --out build/master --cels
python scripts/replay.py 82 --out build/master
```

## Check and revise

1. Add checks to the code for every tricky shot. Run them on every frame from approach through withdrawal. Fix any broken grip, extra limb, incorrect overlap, or clipped object. Compare the sequence in motion before and after the fix. If a change affects shared code or artwork, rebuild every affected format in full.
2. Follow the [review and delivery guide](references/review.md). Inspect the shot overview, strips of consecutive frames from the MP4, and full-size frames on either side of each cut. Watch in real time with sound, then check whether the action reads on mute. If you can't watch or listen, say so and run the checks you can. Passing tests alone can't establish the quality of a performance.
3. Provide direct links to the finished video, the source scene, and the review materials. Include the command to reproduce the build. List any assumptions, anything you couldn't verify, and any requested phone versions. If a technical issue blocks delivery, save reproducible intermediate files, describe the exact failure, and make clear that the film is unfinished.
