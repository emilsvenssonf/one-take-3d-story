# One-Take 3D Story

A free skill for Claude that makes vertical 3D Shorts, on your own computer. No Blender: Claude writes
the whole 3D scene as code, and a hidden browser window draws it.

You give it a script and a voiceover. Claude builds the 3D scene, times every camera move to the spoken words, renders it,
and adds the sound and captions. No AI video generator.

| Format | What you get | Length |
|---|---|---|
| Story | A first-person story told as one continuous camera take | about 30 s |
| Fast story | The same kind of story with a new shot on every sentence | about 21 s |
| Explainer | A "what if" film cut from realistic outdoor shots, like the helicopter one in the video | about 25 s |

## Install

You need **Claude Code** on your own computer: the Code tab of the Claude desktop app, or `claude` in a terminal.
Then paste this into Claude:

```
Install this skill for me, and set up everything it needs: https://github.com/emilsvenssonf/one-take-3d-story
```

Claude copies the skill, checks what is missing, and downloads it. It only has to do this once.

<details>
<summary>Install it by hand</summary>

**1. Get the programs:** Chrome or Edge (Windows already has Edge), [ffmpeg](https://ffmpeg.org/download.html) and
[Python 3.10 or newer](https://www.python.org/downloads/). On Windows you can use PowerShell:

```powershell
winget install -e --id Gyan.FFmpeg
winget install -e --id Python.Python.3.12
```

**2. Copy the skill.** Windows (PowerShell):

```powershell
$zip = "$env:TEMP\one-take-3d-story.zip"
$out = "$env:TEMP\one-take-3d-story"
Invoke-WebRequest -UseBasicParsing https://github.com/emilsvenssonf/one-take-3d-story/archive/refs/heads/main.zip -OutFile $zip
Expand-Archive $zip $out -Force
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item "$out\one-take-3d-story-main\one-take-3d-story" "$HOME\.claude\skills" -Recurse -Force
```

Mac (Terminal):

```bash
mkdir -p ~/.claude/skills
curl -fL https://github.com/emilsvenssonf/one-take-3d-story/archive/refs/heads/main.tar.gz | tar -xz -C ~/.claude/skills --strip-components=1 one-take-3d-story-main/one-take-3d-story
```

**3. Download the characters, props and skies** (about 1.2 GB, all free to use). Windows:

```powershell
python -m pip install pillow numpy scipy faster-whisper
python "$HOME\.claude\skills\one-take-3d-story\scripts\setup.py"
```

On a Mac, use `python3` and `~/.claude/skills/one-take-3d-story/scripts/setup.py`.

</details>

## Use it

Start a **new** Claude Code session in an empty folder. These are the four prompts from the video. The first three use the
[Everygen](https://everygen.ai) connector, which is a paid service of its own. Without it, put your own text in `script.txt` and
your own recording in `voice/voice.wav`, and start at prompt 4.

**1. Plan**

```
Use Everygen to analyze the channel style of [channel link]. Then give me 10 original story ideas in that style.
For each one: the first sentence (start at the worst moment), the twist, and the last shot. First person, one location, two or
three characters, one object that matters. No real people, no brands, and nothing that copies one of their stories.
```

**2. Script**

```
Use Everygen to turn idea #__ into a script of 70 to 100 words. Start at the worst moment, make it worse, then the twist, then a
warm ending. Short sentences. Every sentence must show something a camera can see. The last shot leads back into the first one.
Save it as script.txt in this folder.
```

**3. Voiceover**

```
Show me the Everygen voices. When I've picked one, make the voiceover from script.txt in a single take and save it as
voice/voice.wav in this folder.
```

**4. The animation**

```
Use the one-take-3d-story skill to turn this into a finished vertical 3D Short, in the fast story format. The approved script is
script.txt and the final voiceover is voice/voice.wav. Put a new picture on every sentence, timed to the words, and never hold one
shot longer than two seconds. Show me the stills before the full render. When I approve them, render it, add the sound and
captions, and give me the finished video.
```

For a "what if" video like the helicopter one, say "explainer format" instead of "fast story format".

## Good to know

- **Claude stops once** to show you the stills. Approve them before the long render.
- **Render time** on an RTX 5080: about 1.5 minutes for an explainer and 5 minutes for a story with six people. Slower cards take longer. A computer without a graphics card is not tested.
- **Coming from the Blender version?** Run setup once more. It keeps the characters and props you already have. Scenes made for the old version need changes
  before they build; the four examples show how.
- **Tested on Windows 11** with an NVIDIA card. The Mac steps are not tested yet. If something breaks,
  [open an issue](https://github.com/emilsvenssonf/one-take-3d-story/issues).
- **Make your own stories.** Copy the pace and the camera work of a channel you like, never its scripts, characters or shots.

**Remove it:** delete `.claude/skills/one-take-3d-story` and `.cache/one-take-3d-story` in your home folder.

## License

The skill is [MIT](LICENSE). The bundled sound effects are CC0, with their sources in each `sfx/CREDITS.txt`. The Poppins font is
under the SIL Open Font License. Setup downloads [three.js](https://threejs.org) (MIT), MakeHuman characters (CC0) and props from
[Poly Haven](https://polyhaven.com) (CC0). The basic body comes out of the MPFB package on blender.org: only its data files are used, nothing in it is run.

Not affiliated with Anthropic, YouTube or any YouTube channel.
