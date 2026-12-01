# Clip Studio: instructions for Claude

## Editing style (default; change it to your own)
- 1080x1920, 30 fps, master to -14 LUFS. Shorts 15-35 s: setup -> payoff, then hold ~1 s on the reaction.
- Captions: Bangers (thick slanted comic font), word by word, centred at y 1500 (78% down), white with a black stroke, one key word in yellow.
  Montserrat Black for serious clips. Fonts in brand/fonts; burn with libass (ass=captions.ass:fontsdir=brand/fonts).
- Hard cuts only; reframe by cutting to a new crop, never animated zooms. No transitions, no serif fonts, no busy graphics.
- Open on the peak: render.py -> scripts/hook_first.py -> scripts/add_music.py (quiet music bed under speech, subtle SFX).
  Put the music credit line it prints in the caption / description.
- Never use copyrighted music. Only clip footage you are allowed to use; credit the streamer in every caption.

## Pipeline
1. Long video in inbox/. 2. `python3 pipeline/analyze.py inbox/<file>` -> work/<stem>/ (words, loudness, motion, candidates).
3. `python3 pipeline/review.py work/<stem>`: LOOK at every grid and read every transcript; drop weak candidates.
4. One spec per clip in specs/<stem>/<slug>.json (fields at the top of pipeline/render.py), then render.
5. Check each export (frame grid + loudness) before calling it done. Aim for 8-15 clips per long stream.
- Streams with a webcam can drift out of lip-sync: `python3 scripts/cam_lag.py <section.mp4> x,y,w,h` and add "cam_lag" to the spec.

## Titles
- Title / first line = the hook, <= 60 chars, the tension not the punchline, the searchable name (game, streamer) early, max 1-2 emoji.
- Caption: hook + "Clip from <creator>'s stream." + 3-5 hashtags. Never reuse a caption on an account.

## Your setup (fill in)
- Accounts and posting tool: ...
- Posting times / volume: ...
- Approval rules: ...
