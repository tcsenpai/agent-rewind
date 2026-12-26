#!/usr/bin/env python3
"""Fetch a royalty-free track (Kevin MacLeod, incompetech.com, CC BY 4.0) and write music.json.
Tempo / first-beat offsets are pre-measured (onset autocorrelation, checked on the real files), so no numpy needed.

usage: fetch_music.py --out music [--pick "Digital Lemonade"]
       fetch_music.py --out music --file my.mp3 --bpm 124 --offset 0.2 --credit "Title by Artist (CC0)"   # bring your own

Attribution is mandatory for CC BY: build.py prints it in the outro automatically. Nobody has listened to the pick for you."""
import argparse, json, os, urllib.parse, urllib.request

TRACKS = {  # title: (bpm, first-beat offset s, duration s, vibe)
    'Digital Lemonade': (120.2, 0.10, 180, 'bright, bouncy, upbeat electronic'),
    'Voxel Revolution': (123.0, 0.24, 130, 'driving, cinematic-electronic'),
    'Reformat':         (139.7, 0.36, 219, 'fast, high-energy, constant drive'),
    'Newer Wave':       (110.0, 0.50, 175, 'retro synth-pop'),
    'Ouroboros':        (107.7, 0.39, 162, 'dark, pulsing'),
    'Pixelland':        (114.8, 0.23, 234, 'playful chiptune-ish'),
    'Hyperfun':         (99.4, 0.13, 233, 'laid-back fun'),
}
DEFAULT = 'Digital Lemonade'

def fetch(title, out):
    os.makedirs(out, exist_ok=True)
    f = os.path.join(out, title.replace(' ', '_') + '.mp3')
    if not os.path.exists(f) or os.path.getsize(f) < 100000:
        url = 'https://incompetech.com/music/royalty-free/mp3-royaltyfree/' + urllib.parse.quote(title) + '.mp3'
        req = urllib.request.Request(url, headers={'User-Agent': 'agent-rewind'})
        with urllib.request.urlopen(req, timeout=120) as r, open(f, 'wb') as o:
            o.write(r.read())
    return f

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='music'); ap.add_argument('--pick', default=DEFAULT)
    ap.add_argument('--file'); ap.add_argument('--bpm', type=float); ap.add_argument('--offset', type=float, default=0.0); ap.add_argument('--credit', default='')
    a = ap.parse_args()
    if a.file:
        if not a.bpm: raise SystemExit('--file needs --bpm (cuts land on the beat grid)')
        m = dict(title=os.path.basename(a.file), artist=a.credit or 'unknown', site='', license='see credit', file=os.path.abspath(a.file), bpm=a.bpm, offset=a.offset)
    else:
        if a.pick not in TRACKS: raise SystemExit('pick one of: ' + ', '.join(TRACKS))
        bpm, off, dur, vibe = TRACKS[a.pick]
        m = dict(title=a.pick, artist='Kevin MacLeod', site='incompetech.com', license='CC BY 4.0', file=os.path.abspath(fetch(a.pick, a.out)), bpm=bpm, offset=off)
    os.makedirs(a.out, exist_ok=True)
    json.dump(m, open(os.path.join(a.out, 'music.json'), 'w'), indent=1)
    print('music:', m['title'], '-', m['artist'], f"({m['bpm']} bpm)")

if __name__ == '__main__':
    main()
