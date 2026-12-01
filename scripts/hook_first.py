#!/usr/bin/env python3
"""Hook-first edit (brand sheet v6, approved 2026-11-30): open the clip with a 1-1.5 s flash of its loudest reaction, then play it
from the start. Run on the RENDERED clip (captions/title burned in) BEFORE add_music.py.

Usage: python3 scripts/hook_first.py IN.mp4 OUT.mp4 [--at SECONDS] [--dur 1.2]
--at = where in IN the hook starts (default: the loudest 1.2 s window in the last 70% of the clip).
"""
import argparse, subprocess, json, re

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

def loudest(p, d, win):
    out = subprocess.run(['ffmpeg', '-v', 'info', '-i', p, '-af', 'astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    t, rows = None, []
    for line in out.splitlines():
        m = re.search(r'pts_time:([\d.]+)', line)
        if m: t = float(m.group(1))
        m = re.search(r'RMS_level=(-?[\d.]+|-inf)', line)
        if m and t is not None and m.group(1) != '-inf': rows.append((t, float(m.group(1))))
    start = d * 0.3
    best, bt = -999, start
    for i, (t, _) in enumerate(rows):
        if t < start or t + win > d - 0.5: continue
        vals = [v for tt, v in rows if t <= tt < t + win]
        if vals and sum(vals) / len(vals) > best: best, bt = sum(vals) / len(vals), t
    return bt

def main():
    a = argparse.ArgumentParser(); a.add_argument('inp'); a.add_argument('out'); a.add_argument('--at', type=float); a.add_argument('--dur', type=float, default=1.2)
    o = a.parse_args(); d = dur(o.inp)
    at = o.at if o.at is not None else loudest(o.inp, d, o.dur)
    fc = (f"[0:v]trim={at}:{at+o.dur},setpts=PTS-STARTPTS[hv];[0:a]atrim={at}:{at+o.dur},asetpts=PTS-STARTPTS,afade=t=out:st={o.dur-0.08}:d=0.08[ha];"
          f"[0:v]setpts=PTS-STARTPTS[mv];[0:a]asetpts=PTS-STARTPTS[ma];[hv][ha][mv][ma]concat=n=2:v=1:a=1[v][a]")
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', o.inp, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', o.out])
    print(json.dumps({'hook_at': round(at, 2), 'hook_dur': o.dur, 'total': round(d + o.dur, 2)}))

if __name__ == '__main__':
    main()
