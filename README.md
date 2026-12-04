# Claude video creation skills

Make pro motion-graphics videos with an AI agent, without After Effects.
Drop these skills into Claude Code (or any agent that reads `SKILL.md` skills) and ask for a video:
the agent writes the script, you generate the voice, and it builds a code-driven video where every
animation lands on a spoken word.

**Stack:** [HyperFrames](https://www.npmjs.com/package/hyperframes) (HTML → MP4) · GSAP · Three.js · KaTeX ·
faster-whisper · ffmpeg. Works in Bangla, English and any language Whisper knows.

## Skills

| Skill | What it does |
|---|---|
| [`motion-video`](skills/motion-video/SKILL.md) | The main pipeline: plan → script → voice → word timing → build → lint/snapshot → render → mix → verify. Includes a 19-effect playbook, a build template (GSAP + Three.js + KaTeX + sound mix), and render/verify scripts. |
| [`voice-script`](skills/voice-script/SKILL.md) | Writes ElevenLabs v3 voice-over scripts with emotion tags, paste-ready, kept word-for-word in sync with the timing script. |
| [`word-sync`](skills/word-sync/SKILL.md) | faster-whisper word timestamps + character alignment to your exact script, so `T(3, "word")` returns when that word is spoken. |
| [`reference-analysis`](skills/reference-analysis/SKILL.md) | Measures a reference video's cuts, beats, pace and loudness; editing guide with 5 pace levels, the 12 animation principles in GSAP, 60-30-10 colour, and own-footage editing. |

## Install

One line (Claude Code, all skills, for every project):

```bash
git clone --depth 1 https://github.com/SMRsaimon/claude-video-creation-skill /tmp/cvcs && mkdir -p ~/.claude/skills && cp -r /tmp/cvcs/skills/* ~/.claude/skills/
```

Other ways:

- **One project only:** copy `skills/<name>` into `<project>/.claude/skills/`.
- **Claude Code plugin marketplace:** `/plugin marketplace add SMRsaimon/claude-video-creation-skill`, then install `motion-video-skills`.
- **skills CLI** (works with other agents too): `npx skills add SMRsaimon/claude-video-creation-skill`.
- **Any other agent:** point it at a skill's `SKILL.md`; the scripts are plain Python and Bash.

## Requirements

- **Node.js 22+** (for `npx hyperframes`, which brings its own headless Chrome)
- **ffmpeg** on PATH
- **Python 3.10+** with `pip install faster-whisper numpy` (the Whisper model, ~1.6 GB, downloads on first use; CPU is fine)
- An **ElevenLabs** account for the voice (or record your own voice; any audio file works)

Then set up a studio folder once (pinned npm packages, local GSAP/Three.js/KaTeX/fonts, starter sound effects):

```bash
bash ~/.claude/skills/motion-video/scripts/setup_studio.sh ~/motion-studio
```

## Example prompt

> Use the motion-video skill. Make a 45-second vertical Short in Bangla explaining how compound interest works,
> for students. Pace level 3, dark style with a yellow accent, a Growth Curve for the numbers and one 3D scene.
> Write the script and effect plan first, then wait for my voice file.

Then: generate the voice in ElevenLabs from the script it writes, save it as `videos/<name>/voice/voice.mp3`,
and tell the agent to continue. It aligns the words, builds, snapshots and checks the frames, renders,
mixes and verifies.

A tiny end-to-end example (script + effect plan) is in [`examples/hello-short/`](examples/hello-short); the
build template's demo scenes are written for it.

## How it works

```
script.json ──► ElevenLabs ──► voice.mp3 ──► faster-whisper ──► words.json ──► align ──► aligned.json
                                                                                              │
effect plan ──► tools/build.py (GSAP timeline, T(line,"word") times, Three.js, KaTeX, SFX cues)
                     │                                   │
                     ▼                                   ▼
            project/index.html ──► hyperframes lint / snapshot / render      audio/mix.m4a (ducked, -14 LUFS)
                                              │                                   │
                                              └──────────► mux + cover + verify ◄─┘
```

## Repository layout

```
skills/<name>/SKILL.md      instructions + YAML frontmatter (name, description)
skills/<name>/references/   longer guides loaded only when needed
skills/<name>/scripts/      runnable helpers
examples/                   a sample script and effect plan
.claude-plugin/             plugin marketplace manifest
```

## Credits

- Complementary skills for B-roll, explainers, object separation and sound design:
  [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics).
- Made by [SMRsaimon](https://github.com/SMRsaimon) for the YouTube channel **Learn With Saimon**.

## Licence

MIT, see [LICENSE](LICENSE). Third-party packages installed by `setup_studio.sh` keep their own licences.
Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).
