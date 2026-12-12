# Cel Animation Studio · Make cartoons with code

A skill for Codex and Claude Code. Give your character a goal, attach any drawings you want to use, and ask for a cartoon. Your agent writes the scene, draws and animates it in code, adds sound, and checks the finished MP4. A single sentence is enough to get started.

**[Download the skill (ZIP)](https://github.com/frieddum/cel-animation-studio/releases/latest/download/cel-animation-studio.zip)** · [Watch with sound](https://github.com/frieddum/cel-animation-studio/releases/download/v1.0.0/owl-wide.mp4) · [Watch in portrait](https://github.com/frieddum/cel-animation-studio/releases/download/v1.0.0/owl-vertical.mp4) · [The hand and the button](https://github.com/frieddum/cel-animation-studio/releases/download/v1.0.0/button.mp4)

![Five More Minutes. An owl tries to silence an alarm clock](docs/demo.gif)

*Five More Minutes* · 8 seconds, 5 shots, 192 frames. The GIF is a small preview. The MP4 includes sound.

## Your first cartoon

1. Download the ZIP above and unzip it. Open the `cel-animation-studio` folder containing `SKILL.md` in Codex or Claude Code. Give the agent access to the files and terminal.
2. Send your agent the following message.

> Read SKILL.md and review the code in this skill. Install the entire cel-animation-studio folder in the skills directory for the agent I'm using. Preserve any edits I've already made. Check for Python, FFmpeg with libx264, and ffprobe. Create a separate environment and install the dependencies from requirements.txt. Build the owl demo in a separate working directory, check the result, and give me a link to the MP4. Help me install anything that's missing. Keep everything local and leave cloud services off.

3. Start a new chat in your project folder. If the agent can't find the skill, give it the path to the unzipped `SKILL.md`. Try a request like this one.

> Use cel-animation-studio to make a funny 12-second cartoon about a crab on his first day at the coat check. He has to give each customer back exactly what they handed in. Come up with three different endings. Pick the funniest one that works without dialogue and make it into an MP4. Draw original characters. Show what happens to the claim ticket and the crab's claws, and check which parts overlap. Add sound effects. Give me the finished video, the source file, and a short version for phones.

You can also bring a comic, an earlier episode, or just a line of dialogue. For a sequel, attach the last version you approved and say what needs to stay the same. If something looks odd, give the agent a timestamp and describe what you see. For example, “At 3.4 seconds the claw goes through the counter. Show me the frames on either side and the individual layers, fix the problem, and render it again.”

## Look inside a frame

![A hand presses a button at different heights](docs/arm.gif)

In the [button study](assets/press.py), the fingertip leads the hand, the shoulder follows the torso, and the lengths of the upper arm and forearm determine the elbow position. In the [owl short](assets/short.py), the tips of the wing cover the clock handle. Then the rim of the jar hides the clock face. The scene marks specific points where the renderer checks which drawing actually appears on top.

![Transparent layers and final composite for frame 82](docs/layers.jpg)

The skill gives your agent a production workflow and a small renderer. Python runs scenes that someone has written. A new story and new movements require changes to the code. The built-in checks catch specific errors. You'll still need to watch the film to judge the acting, anatomy, and comic timing.

## Run it yourself

You'll need Python 3.10 or later, Pillow, NumPy, FFmpeg, and ffprobe. See [setup instructions for Windows, macOS, and Linux](references/build.md). Once the dependencies are installed, use the Python interpreter from that environment. Run these commands from the skill folder.

```sh
python scripts/studio.py --out build/wide --cels
python scripts/replay.py 82 --out build/wide
python scripts/studio.py --out build/tall --portrait
python scripts/studio.py assets/press.py --out build/arm
python scripts/studio.py --init work/film.py
```

The first video is in `build/wide/film.mp4`. Open `build/wide/qa` to see the shot overview and the frames around each point of contact. The last command creates an editable copy of the owl scene in `work/film.py`. Once you've installed the dependencies, you can build both demos offline without paid APIs.

To install the skill manually, copy the whole folder to `~/.codex/skills/cel-animation-studio` or `~/.claude/skills/cel-animation-studio`. Check that `SKILL.md` sits directly inside that folder. The source repository includes tests. Run `python -m unittest discover -s tests -v` from the repository root.

## What's in the skill

- [Story, comedy, and visual style](references/story.md) covers everything from a single-room sitcom and paper sets to pixel art, webtoons, and horror. It also shows how to turn an episode into a standalone short.
- [Camera and editing](references/camera.md) covers shot size, the line of action, eyelines, reactions, cutting on movement, and staging for portrait video.
- [Motion and layering](references/motion.md) covers replacement drawings, weight, walk cycles, hands, cuffs, shadows, and passing a prop between characters.
- [Building a film](references/build.md) walks you through writing a scene, saving transparent PNGs, rendering a single shot, and rebuilding a frame from its layers.
- [Review and delivery](references/review.md) shows how to trace a visual error, record dialogue, check subtitles, and export a smaller copy to share.
