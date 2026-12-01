# JACKSON VIDEO REPO


Clip Studio: turn long streams into finished vertical clips with Claude Code.
Turn long stream VODs into finished vertical clips (9:16, captions, music, loudness) with Claude Code doing the editing.

## What's inside
- `pipeline/analyze.py`: Whisper transcript, loudness, motion and scene cuts, ranked clip candidates
- `pipeline/review.py`: frame grids + transcripts for each candidate, so Claude (or you) can pick the real moments
- `pipeline/render.py`: renders a clip from a small JSON spec: layouts, face-centred crops, punch-ins, word-by-word captions, -14 LUFS
- `scripts/hook_first.py`: opens a clip on its loudest 1.2 s, then plays it from the top
- `scripts/add_music.py`: quiet background music that ducks under speech, plus subtle sound effects; prints the credit line
- `scripts/story_cut.sh`, `cam_lag.py` (fixes webcam lip-sync drift), `fast_scout.py` (long streams), `hls_section.py` (download part of a VOD)
- Optional posting/analytics helpers: `perf_report.py`, `paid_plan.py`, `campaign_scan.js`, `campaign_earnings.py` (fill in `config/channels.json` first)
- Fonts (SIL Open Font License), emoji and sound effects in `brand/` and `assets/sfx/`

## Setup
```
npm install
bash scripts/setup.sh     # FFmpeg, yt-dlp, whisper.cpp + model, face detector
```
Needs Python 3, Node and Git. On a Mac: `brew install python node ffmpeg cmake`.

Music: put royalty-free tracks in `assets/music/popular/` with the names in `list.tsv`
(Kevin MacLeod, incompetech.com, CC BY 4.0: credit him in the caption). The script prints the credit line.

## Use it
1. Put a long video in `inbox/`.
2. `python3 pipeline/analyze.py inbox/<file>` then `python3 pipeline/review.py work/<name>`
3. Write a spec in `specs/<name>/<slug>.json` (fields are documented at the top of `pipeline/render.py`).
4. `python3 pipeline/render.py specs/<name>/<slug>.json`, then `python3 scripts/hook_first.py IN OUT` and `python3 scripts/add_music.py IN OUT --text "<title>"`.

Or just open the folder in Claude Code and say "clip inbox/<file>". `CLAUDE.md` tells it how.
`SETUP_PROMPT.md` is a longer prompt for building your own channel setup (accounts, posting plan, dashboard) from scratch.
