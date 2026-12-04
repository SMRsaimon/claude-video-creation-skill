# Claude video creation skills

Make pro motion-graphics videos with an AI agent, without After Effects.
Give this repo to Claude Code (or any agent that reads `SKILL.md` skills): it sets up a local studio,
writes the script, you generate the voice, and it builds a code-driven video where every animation
lands on a spoken word.

**Stack:** [HyperFrames](https://www.npmjs.com/package/hyperframes) (HTML → MP4) · GSAP · Three.js · KaTeX ·
faster-whisper · ffmpeg. Works in Bangla, English and any language Whisper knows. Runs on a normal laptop CPU.

## Give this to your AI agent

Copy this prompt into Claude Code (or another coding agent) and it does the rest:

```text
Set up the motion-video studio from https://github.com/SMRsaimon/claude-video-creation-skill
Clone it, read AGENTS.md, and follow it exactly: install the skills, run install.sh to build the
studio in ~/video-creation, ask me before anything that needs sudo, run the smoke test until it
prints PASS, then show me the result and walk me through making my first video with FIRST_VIDEO.md.
```

[AGENTS.md](AGENTS.md) is the full step-by-step for the agent.

## Install yourself (one line)

```bash
git clone --depth 1 https://github.com/SMRsaimon/claude-video-creation-skill ~/claude-video-creation-skill && bash ~/claude-video-creation-skill/install.sh --smoke
```

This copies the skills to `~/.claude/skills/`, builds the studio in `~/video-creation` (folders, pinned npm packages,
Python venv with faster-whisper and its model, fonts, sound effects, music, env vars) and renders a verified test video.
It is safe to run again. Options: `--system` (install missing ffmpeg/Node/Python, may ask for sudo), `--no-model`,
`--tts` (local test voice), `--kenney <zip>` (CC0 interface sounds), `--no-skills`, a different studio folder as the first argument.

Other ways to get only the skills:

- **One project:** copy `skills/<name>` into `<project>/.claude/skills/`.
- **Claude Code plugin marketplace:** `/plugin marketplace add SMRsaimon/claude-video-creation-skill`, then install `motion-video-skills`.
- **skills CLI** (other agents too): `npx skills add SMRsaimon/claude-video-creation-skill`.

## Skills

| Skill | What it does |
|---|---|
| [`studio-setup`](skills/studio-setup/SKILL.md) | Builds the whole studio from nothing (folders, ffmpeg/Node/Python checks per OS, pinned HyperFrames/GSAP/Three.js/KaTeX/fonts, faster-whisper + model, SFX, music, optional test TTS, env vars) and proves it with a smoke-test render. |
| [`motion-video`](skills/motion-video/SKILL.md) | The main pipeline: plan → effect table → script → voice → word timing → build → lint → snapshot review → render → mux → verify → YouTube text. 19-effect playbook, build template, render/verify scripts, full audio guide. |
| [`voice-script`](skills/voice-script/SKILL.md) | ElevenLabs v3 scripts with emotion tags, settings, the full tag list, and how to export and place the MP3. |
| [`word-sync`](skills/word-sync/SKILL.md) | faster-whisper word timestamps + character alignment to your exact script, so `T(3, "word")` returns when that word is spoken. |
| [`reference-analysis`](skills/reference-analysis/SKILL.md) | Measures a reference video's cuts, beats, pace and loudness; editing guide with 5 pace levels, the 12 animation principles in GSAP, 60-30-10 colour, and own-footage editing. |

## Requirements

- **Linux, macOS, or Windows with WSL2** (Ubuntu)
- **Node.js 22+**, **ffmpeg**, **Python 3.10+** (`install.sh --system` installs them)
- ~3 GB disk (Whisper model 1.6 GB, HyperFrames' headless Chrome, npm packages); +3 GB with `--tts`
- An **ElevenLabs** account for the final voice (or record your own; any MP3 works)

## Your first video

After setup, the agent follows [FIRST_VIDEO.md](skills/motion-video/references/first-video.md) (copied into the studio):

1. idea → plan (format, language, pace level)
2. effect plan table
3. `script.json` + ElevenLabs script
4. **you** generate the voice in ElevenLabs and save `output/<slug>/voice/elevenlabs_full.mp3`
5. `bash scripts/sync_voice.sh <slug> bn` (transcribe, repair, align)
6. build (`tools/build.py`)
7. lint
8. snapshot review
9. `bash scripts/render.sh output/<slug>` (render, thumbnail, mux, verify)
10. YouTube title, description, tags

Example prompt once the studio exists:

> Use the motion-video skill. Make a 45-second vertical Short in Bangla explaining how compound interest works,
> for students. Pace level 3, dark style with a yellow accent, a Growth Curve for the numbers and one 3D scene.
> Write the script and effect plan first, then wait for my voice file.

## How it works

```
script.json ──► ElevenLabs ──► elevenlabs_full.mp3 ──► faster-whisper ──► words.json ──► align ──► aligned.json
                                                                                                       │
effect plan ──► tools/build.py (GSAP timeline, T(line,"word") times, Three.js, KaTeX, SFX cues)  ◄──────┘
                     │                                        │
                     ▼                                        ▼
            project/index.html ──► lint / snapshot / render     audio/mix.m4a (music + SFX ducked, -14 LUFS)
                                              │                        │
                                              └──► mux + cover thumbnail + verify ──► <slug>.mp4
```

## Repository layout

```
AGENTS.md                   step-by-step setup + first video, for AI agents
install.sh                  one-shot: copy skills + build the studio
skills/<name>/SKILL.md      instructions + YAML frontmatter (name, description)
skills/<name>/references/   longer guides loaded only when needed
skills/<name>/scripts/      runnable helpers
skills/studio-setup/examples/hello-short/   the smoke-test video (script + effect plan)
.claude-plugin/             plugin marketplace manifest
```

## Credits

- Complementary skills for B-roll, explainers, object separation and sound design:
  [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics).
- Made by [SMRsaimon](https://github.com/SMRsaimon) for the YouTube channel **Learn With Saimon**.

## Licence

MIT, see [LICENSE](LICENSE). Packages and sounds installed by `install.sh` keep their own licences
(fonts: SIL OFL; Kenney sounds: CC0). Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).
