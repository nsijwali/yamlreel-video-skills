# yamlreel-video-skills

An [Agent Skill](https://agentskills.io) that lets an AI agent (Claude Code and compatible clients) turn a topic into a
finished short video: YouTube Shorts / Reels / TikTok (vertical 1080x1920), landscape (1920x1080) or square
(1080x1080). The agent writes a YAML spec and renders it locally with the open-source
[yamlreel](https://pypi.org/project/yamlreel/) CLI. You get `video.mp4`, `poster.jpg`, `contact.png` and a ready-to-paste
`share-copy.txt`. Everything runs on your machine and works offline after install. Not for editing existing footage.

<img src="assets/example-contact-sheet.png" alt="Contact sheet of examples/system-design-rate-limiter.yaml, landscape: typed hook, diagram, bullets, stat and end card" width="820">

<sub>Contact sheet of `examples/system-design-rate-limiter.yaml`, rendered with `--no-voice`.</sub>

## This repo is a mirror

The skill's source of truth is `yamlreel/skills/yamlreel-video-skills/` in [nsijwali/yamlreel](https://github.com/nsijwali/yamlreel).
This repo is a read-only mirror of that folder, kept at the root so skill directories can list it. Send pull requests to
yamlreel, not here. `tests/check_mirror.py` fails if any file differs from the copy inside the installed yamlreel.

## Requirements

- macOS or Linux (Windows is untested upstream and unsupported for now)
- Python 3.10+
- `yamlreel>=0.3.7` with the `yamlreel[ffmpeg]` extra. Until 0.3.7 is on PyPI, install from GitHub:
  `pip install "yamlreel[ffmpeg] @ git+https://github.com/nsijwali/yamlreel"`. `scripts/check_setup.py` probes the version
  and features and says how to upgrade.
- DejaVu fonts: macOS `brew install --cask font-dejavu`; Debian/Ubuntu `sudo apt install fonts-dejavu-core`

## Install

Easiest: yamlreel ships the skill itself.

```bash
pip install "yamlreel[ffmpeg] @ git+https://github.com/nsijwali/yamlreel"
yamlreel skill install                          # ~/.claude/skills/yamlreel-video-skills
yamlreel skill install --dest ~/.agents/skills  # other agents
```

Without pip, either of these works. **The target folder name must be `yamlreel-video-skills`** (it has to match the
`name` in `SKILL.md`):

```bash
npx skills add nsijwali/yamlreel-video-skills
git clone https://github.com/nsijwali/yamlreel-video-skills ~/.claude/skills/yamlreel-video-skills
```

Keep one copy: two folders with the same name load twice. Then run
`python3 ~/.claude/skills/yamlreel-video-skills/scripts/check_setup.py` to see what is missing.

## Use

Ask your agent, for example: "make a 15 second Short about Python f-string debugging". The skill asks one round of
questions (or just decides, if you say so), writes a short treatment (idea, hook, key terms, facts) for your approval, drafts
a spec with `yamlreel story`, previews it, checks the contact sheet, renders the final video
and hands back the paths and share copy. See `SKILL.md` for the workflow and `references/` for details.

By hand, from your project folder (never your home folder) and with the full script path:

```bash
cd ~/my-videos
S=~/.claude/skills/yamlreel-video-skills
python3 $S/scripts/render.py videos/demo/spec.yaml --out videos/demo/out   # preview, contact-sheet check, final render
python3 $S/scripts/render.py videos/demo/spec.yaml --out videos/demo/out --stage preview --format vertical
```

The spec and the output folder must be inside the current directory.

Output lands in `<out>/{preview,final}/<format>/`; without `--out` that is `<spec folder>/out`, so pass `--out videos/<slug>/out`
when specs share a folder. The last line printed is `RESULT {json}` with every path. Exit codes: 0 ok, 1 yamlreel
error or timeout, 2 preflight refused, 3 preview warnings block the final render, 4 bad arguments.

## What is inside

| Path | Purpose |
| --- | --- |
| `SKILL.md` | agent instructions and frontmatter |
| `scripts/check_setup.py` | environment check, optional install, smoke render |
| `scripts/render.py` | preflight (no TODOs, secrets or remote voice URLs; refuses home and `/`), validate, preview, final render |
| `references/` | directing principles and critic rubric, scene types, writing guide, troubleshooting, optional voiceover, optional polish (audit, sound effects) |
| `examples/` | system-design explainer, code tip, product launch (all render with `--no-voice`) |
| `tests/check_mirror.py` | checks that this repo matches the skill bundled in yamlreel |

## Safety

Renders are music only by default. Voiceover is bring-your-own and local only. Specs are scanned for secrets before
rendering, nothing is uploaded, and no voice, watermark or personal file is bundled.

## Tests

```bash
python3 tests/check_mirror.py          # identical to `yamlreel skill path`?
python3 tests/check_mirror.py --smoke  # also one preview render
```

## License

MIT, see `LICENSE`. yamlreel is a separate MIT-licensed project by the same author.
