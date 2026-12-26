#!/usr/bin/env python3
"""agent-rewind: one command from your agent logs to a shareable year-end video.

    python3 rewind.py                  # detect agents, scan, build, render -> ./agent-rewind-<year>/
    python3 rewind.py --no-video       # HTML only (no Chrome/ffmpeg needed)
    python3 rewind.py --vertical       # also a 1080x1920 cut for Shorts/Reels/TikTok

Stdlib only. Needs ffmpeg + Chrome/Chromium/Edge/Brave for the mp4 (not for the HTML). Reads local logs, writes only
aggregates, and checks its own output for leaks of your username, hostname and project names before telling you to share."""
import argparse, datetime, getpass, json, os, re, shutil, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(HERE, 'scripts')
PY = sys.executable
STOP = set('users home coding projects project documents desktop github source claude worktrees agents applications library support work code workspace '
           'workspaces src repos repo dev tmp private var opt mnt media data test tests demo temp node modules default main master'.split())

def say(msg): print(msg, flush=True)
def run(args, **k): return subprocess.run([PY] + args, check=True, **k)

def detect(home):
    found = {}
    if os.path.isdir(os.path.join(home, '.claude', 'projects')): found['claude'] = os.path.join(home, '.claude', 'projects')
    if os.path.isdir(os.path.join(home, '.codex', 'sessions')): found['codex'] = os.path.join(home, '.codex', 'sessions')
    if os.path.isfile(os.path.join(home, '.hermes', 'state.db')): found['hermes'] = os.path.join(home, '.hermes', 'state.db')
    return found

def privacy_check(html_path, extra_tokens, allow):
    h = open(html_path, errors='ignore').read()
    h = re.sub(r'data:audio/[a-z0-9]+;base64,[A-Za-z0-9+/=]+', '', h)       # random base64 would cause false hits
    hay = h.lower()
    tokens = {getpass.getuser().lower(), socket.gethostname().split('.')[0].lower(), os.path.basename(os.path.expanduser('~')).lower()}
    tokens |= extra_tokens
    # words that live in the template itself (scene text, tool names) are not leaks
    tpl = ''
    for f in ('scenes.js', 'engine.js', 'style.css'):
        tpl += open(os.path.join(HERE, 'assets', f), errors='ignore').read().lower()
    tokens = {t for t in tokens if len(t) >= 4 and t not in STOP and t not in allow and not re.search(r'(?<![a-z0-9])' + re.escape(t) + r'(?![a-z0-9])', tpl)}
    hits = {t: len(re.findall(r'(?<![a-z0-9])' + re.escape(t) + r'(?![a-z0-9])', hay)) for t in sorted(tokens)}
    return {t: n for t, n in hits.items() if n}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--year', type=int, default=datetime.date.today().year)
    ap.add_argument('--out'); ap.add_argument('--no-video', action='store_true'); ap.add_argument('--vertical', action='store_true')
    ap.add_argument('--claude-root', action='append', default=[], help='extra ~/.claude/projects dir (another machine, synced copy)')
    ap.add_argument('--music', default='Digital Lemonade', help='track title (see scripts/fetch_music.py) ')
    ap.add_argument('--music-file'); ap.add_argument('--music-bpm', type=float); ap.add_argument('--music-offset', type=float, default=0.0); ap.add_argument('--music-credit', default='')
    ap.add_argument('--theme', action='append', default=[], help='"Label=regex" mapping project folders to a public label (repeatable)')
    ap.add_argument('--asked', action='append', default=[], help='a harmless thing you asked your agent (repeatable; shown in the video)')
    ap.add_argument('--repo', default='github.com/tcsenpai/agent-rewind', help='link shown in the outro')
    ap.add_argument('--allow', action='append', default=[], help='word the privacy check should ignore')
    ap.add_argument('--machines', type=int, default=1); ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    home = os.path.expanduser('~'); out = os.path.abspath(a.out or f'agent-rewind-{a.year}'); work = os.path.join(out, '.work')
    os.makedirs(work, exist_ok=True); t0 = time.time()

    say(f'\n  agent-rewind {a.year}\n  ────────────────────')
    found = detect(home)
    if not found and not a.claude_root: sys.exit('  No agent logs found (looked for Claude Code, Codex, Hermes). Pass --claude-root PATH if they live elsewhere.')
    say('  found: ' + ', '.join(found) + (f' (+{len(a.claude_root)} extra root)' if a.claude_root else ''))

    # 1. scan
    sc, sx, sh = os.path.join(work, 'claude.json'), os.path.join(work, 'codex.json'), os.path.join(work, 'hermes.json')
    roots = ([found['claude']] if 'claude' in found else []) + a.claude_root
    if roots:
        say('  scanning Claude Code …')
        run([os.path.join(S, 'scan_claude_code.py'), '--year', str(a.year), '--out', sc] + sum([['--root', r] for r in roots], []))
    else:  # empty stub so the pipeline works for Codex/Hermes-only users
        json.dump(dict(agent='claude-code', prompts=0, turns=0, tokens_in=0, tokens_out=0, cache_read=0, edits=0, subagent_msgs=0, sessions=0, tool_calls=0,
                       tools={}, models={}, projects_turns={}, projects_tokens={}, months={}, hours={}, weekdays={}, bash={}, langs={}, days={}), open(sc, 'w'))
    if 'codex' in found:
        say('  scanning Codex …'); run([os.path.join(S, 'scan_codex.py'), '--year', str(a.year), '--out', sx])
    if 'hermes' in found:
        say('  scanning Hermes …'); run([os.path.join(S, 'scan_hermes.py'), '--out', sh])

    # 2. music
    say('  fetching music (royalty free, CC BY) …')
    mdir = os.path.join(work, 'music')
    mcmd = [os.path.join(S, 'fetch_music.py'), '--out', mdir]
    if a.music_file: mcmd += ['--file', a.music_file, '--bpm', str(a.music_bpm or 0), '--offset', str(a.music_offset), '--credit', a.music_credit]
    else: mcmd += ['--pick', a.music]
    run(mcmd)

    # 3. build
    themes = {}
    for t in a.theme:
        k, _, rx = t.partition('=');  themes[k.strip()] = rx.strip()
    cfg = dict(year=a.year, repo=a.repo, machines=a.machines, themes=themes, asked=a.asked)
    cfgp = os.path.join(work, 'config.json'); json.dump(cfg, open(cfgp, 'w'))
    bcmd = [os.path.join(S, 'build.py'), '--claude', sc, '--music', os.path.join(mdir, 'music.json'), '--config', cfgp, '--out', out]
    if os.path.exists(sx): bcmd += ['--codex', sx]
    if os.path.exists(sh): bcmd += ['--hermes', sh]
    say('  building the page …'); run(bcmd)
    html = os.path.join(out, 'combo.html'); data = json.load(open(os.path.join(out, 'data.json')))
    meta = json.load(open(os.path.join(out, 'meta.json')))

    # 4. privacy self-check
    extra = set()
    try:
        for k in json.load(open(sc)).get('projects_turns', {}):
            extra |= {w.lower() for w in re.split(r'[^A-Za-z0-9]+', k) if len(w) >= 5}
    except Exception: pass
    leaks = privacy_check(html, extra, {w.lower() for w in a.allow})
    if leaks:
        say('\n  ⚠  PRIVACY CHECK FAILED: these words from your machine appear in the page: ' + ', '.join(f'{k}×{v}' for k, v in leaks.items()))
        say('     Do not share yet. Rename via --theme/--asked, or pass --allow WORD if it is public/harmless.')
    else:
        say('  privacy check: no username, hostname or project name found in the page ✓')
    open(os.path.join(out, 'PRIVACY.txt'), 'w').write('FAILED: ' + ', '.join(leaks) + '\n' if leaks else 'OK: no username/hostname/project names found in combo.html\n')

    # 5. render
    mp4 = None
    if not a.no_video:
        try:
            say(f"  rendering {meta['seconds']:.0f}s of video ({a.workers} workers) …")
            mp4 = os.path.join(out, f'agent-rewind-{a.year}.mp4')
            run([os.path.join(S, 'render.py'), html, mp4, os.path.join(out, 'combo.mp3'), str(meta['seconds']), '--workers', str(a.workers)])
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(meta['seconds'] * .62), '-i', mp4, '-vf', 'scale=1200:675', '-frames:v', '1', os.path.join(out, 'poster.jpg')])
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(meta['seconds'] * .55), '-t', '6', '-i', mp4, '-vf',
                            'fps=12,scale=560:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse', os.path.join(out, 'preview.gif')])
            if a.vertical:
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-filter_complex',
                    '[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:6[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2',
                    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'copy', os.path.join(out, f'agent-rewind-{a.year}-vertical.mp4')], check=True)
        except (subprocess.CalledProcessError, SystemExit) as e:
            say(f'  video step failed ({e}); the interactive page is still in {html}')
            mp4 = None

    # 6. share text
    C, H, X = data['C'], data['H'], data['X']
    tt = C['tool_total'] + H['tools'] + X['tools']; to = C['tok_out'] + H['tout']
    names = ' + '.join(data['agentNames'])
    share = f"""My coding agents in {a.year} ({names}): {tt:,} tool calls, {to/1e6:,.0f}M tokens written, {data['activeDays']} active days.
Archetype: {data['archetype']['name']} — {data['archetype']['line']}
Make yours in one command: {a.repo}
#AgentRewind #{a.year}Rewind
"""
    open(os.path.join(out, 'SHARE.md'), 'w').write(share)
    shutil.rmtree(work, ignore_errors=True)

    say(f'\n  done in {time.time()-t0:.0f}s → {out}')
    for f in ['combo.html', os.path.basename(mp4) if mp4 else None, 'poster.jpg', 'preview.gif', f'agent-rewind-{a.year}-vertical.mp4', 'SHARE.md', 'PRIVACY.txt']:
        if f and os.path.exists(os.path.join(out, f)): say(f'    {f}')
    say(f"\n  Archetype: {data['archetype']['name']}\n  Open combo.html in a browser (click to play with music), or share the mp4.\n")

if __name__ == '__main__':
    main()
