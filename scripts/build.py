#!/usr/bin/env python3
"""Build the shareable 'combined' rewind page from normalized stats (scan_*.py output).

usage: build.py --claude stats_claude.json [--hermes stats_hermes.json] [--codex stats_codex.json]
                --music music/music.json [--config config.json] --out pub

config.json (all optional):
{ "repo": "github.com/you/agent-rewind",
  "machines": 1,
  "themes": {"Day job": "regex-on-project-folder", "Side projects": "side|lab"},   # first match wins, else "Everything else"
  "asked": ["Short, non-sensitive things you asked your agents", "..."],           # empty = scene is dropped
  "year": 2026 }

PRIVACY: the output embeds ONLY aggregates. Project folder names, session titles, prompts, paths and the full bash
command lines never reach the page: bash is reduced to an allow-listed first word, tools to a fixed allow-list,
projects to the theme labels you configure (default: 'Main project' / 'Everything else')."""
import argparse, json, os, re, subprocess, base64, datetime, collections as C

ap = argparse.ArgumentParser()
ap.add_argument('--claude', required=True); ap.add_argument('--hermes'); ap.add_argument('--codex')
ap.add_argument('--music', required=True); ap.add_argument('--config'); ap.add_argument('--out', default='pub')
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__)); assets = os.path.join(here, '..', 'assets')
cfg = json.load(open(a.config)) if a.config else {}
cl = json.load(open(a.claude))
he = json.load(open(a.hermes)) if a.hermes else None
cx = json.load(open(a.codex)) if a.codex else None
mu = json.load(open(a.music))
year = int(cfg.get('year', 2026))

def fam(m):
    for k in ('opus', 'sonnet', 'haiku', 'fable'):
        if k in m: return k.capitalize()
    return None
famc = C.Counter()
for m, n in cl['models'].items():
    f = fam(m)
    if f: famc[f] += n
rules = cfg.get('themes') or {}
th, tot = C.Counter(), C.Counter()
ranked = sorted(cl['projects_turns'].items(), key=lambda x: -x[1])
for i, (p, n) in enumerate(ranked):
    lab = next((k for k, rx in rules.items() if re.search(rx, p, re.I)), None)
    if lab is None: lab = 'Main project' if (not rules and i == 0) else 'Everything else'
    th[lab] += n
themes = th.most_common()
TOOLS = ['Bash', 'Read', 'Edit', 'Write', 'SendMessage', 'Agent', 'ToolSearch', 'Grep', 'Glob']
ALLOW = {'cd', 'git', 'docker', 'python3', 'python', 'grep', 'rg', 'bun', 'npm', 'pnpm', 'node', 'curl', 'ssh', 'gh', 'uv', 'sed', 'find', 'make', 'cargo', 'go', 'ls', 'cat'}
bashTop = sorted([[k, v] for k, v in cl.get('bash', {}).items() if k in ALLOW], key=lambda x: -x[1])[:7]
days = {}
for d, n in cl['days'].items(): days[d] = days.get(d, 0) + n
if he:
    for d, n in he['days'].items(): days[d] = days.get(d, 0) + n
if not days: raise SystemExit('no activity found for this year')
d0 = min(days); d1 = max(days)
cur = datetime.date.fromisoformat(d0); end = datetime.date.fromisoformat(d1); series = []
while cur <= end:
    k = cur.isoformat(); series.append([k, days.get(k, 0), 0]); cur += datetime.timedelta(1)
active = sum(1 for s in series if s[1] > 0)
span = (end - datetime.date.fromisoformat(min(cl['days'] or days))).days + 1
Cd = dict(asst=cl['turns'], user=cl['prompts'], tok_out=cl['tokens_out'], tok_in=cl['tokens_in'], cache_r=cl['cache_read'],
          edits=cl['edits'], sub=cl['subagent_msgs'], sessions=cl['sessions'], tool_total=cl['tool_calls'],
          tools={k: cl['tools'].get(k, 0) for k in TOOLS}, month=cl['months'], hour={int(k): v for k, v in cl['hours'].items()},
          wd={int(k): v for k, v in cl['weekdays'].items()}, themes=themes, fam=famc.most_common(),
          models=sorted(cl['models'].items(), key=lambda x: -x[1])[:8], langsTop=sorted(cl['langs'].items(), key=lambda x: -x[1])[:8],
          bashTop=bashTop, topdays=sorted(cl['days'].items(), key=lambda x: -x[1])[:5])
Hd = dict(sessions=0, cron=0, human=0, msgs=0, tools=0, tin=0, tout=0, cache=0, reasoning=0, api=0, cost=0, skills=0)
if he:
    Hd.update(sessions=he['sessions'], cron=he['cron_sessions'], human=he['sessions'] - he['cron_sessions'], msgs=he['messages'],
              tools=he['tool_calls'], tin=he['tokens_in'], tout=he['tokens_out'], cache=he['cache_read'], reasoning=he['reasoning_tokens'],
              api=he['api_calls'], cost=he['cost_usd'], skills=he['skill_loads'])
Xd = dict(sessions=cx['sessions'] if cx else 0, user=cx['prompts'] if cx else 0, tools=cx['tool_calls'] if cx else 0)
agents = 1 + bool(he) + bool(cx)

# archetype: first rule that fires wins. Edit freely.
spawn = cl['tools'].get('Agent', 0); msgs = cl['tools'].get('SendMessage', 0)
def n(x): return f'{x:,}'
if Hd['cron'] and Hd['cron'] > 0.5 * max(Hd['sessions'], 1):
    arch = dict(name='The Night Shift Manager', line='Your agents clock in while you sleep.', proof=[f"{n(Hd['cron'])} scheduled sessions", f'{active} active days'])
elif spawn > 1000:
    arch = dict(name='The Orchestrator', line="Doesn't type much. Delegates to agents that delegate to agents.", proof=[f'{n(spawn)} agents spawned', f'{n(msgs)} agent-to-agent messages'])
elif cl['tools'].get('Bash', 0) > 0.5 * max(cl['tool_calls'], 1):
    arch = dict(name='The Shell Whisperer', line='Everything is a command. Everything.', proof=[f"{n(cl['tools'].get('Bash', 0))} shell commands"])
elif cl['edits'] > 0.1 * max(cl['turns'], 1):
    arch = dict(name='The Pair Programmer', line='Reads a little, edits a lot.', proof=[f"{n(cl['edits'])} file edits"])
else:
    arch = dict(name='The Explorer', line='Asks a lot, reads everything.', proof=[f"{n(cl['tools'].get('Read', 0))} files read"])
rec = []
rec.append([n(cl['edits']), 'files edited']); rec.append([n(cl['sessions']), 'Claude Code sessions']); rec.append([n(cl['subagent_msgs']), 'subagent messages'])
if he: rec += [[f"${n(he['cost_usd'])}", 'estimated Hermes bill'], [n(he['skill_loads']), 'skills loaded'], [f"{he['longest_session_days']} days", 'longest-running agent session']]
else: rec += [[n(spawn), 'subagents spawned'], [n(cl['tools'].get('Read', 0)), 'files read'], [n(max(list(cl['days'].values()) or [0])), 'prompts on the busiest day']]
D = dict(H=Hd, C=Cd, X=Xd, series=series, ccDays=span, askedFun=cfg.get('asked', []), repo=cfg.get('repo', 'github.com/you/agent-rewind'),
         archetype=arch, recordTiles=rec[:6], agentCount=agents, machines=cfg.get('machines', 1), activeDays=active,
         shellEvery=round(86400 / max(cl['tools'].get('Bash', 1) / span, 1e-9)), year=year,
         agentNames=['Claude Code']+(['Hermes'] if he else [])+(['Codex'] if cx else []),
         music=dict(title=mu['title'], artist=mu['artist'], site=mu['site'], license=mu['license']))

bpm = mu['bpm']; bar = 240 / bpm; bars = 35 - (0 if D['askedFun'] else 3); total = bars * bar + .3
os.makedirs(a.out, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(mu['offset']), '-i', mu['file'], '-t', str(total), '-af',
                f'afade=t=in:d=0.05,afade=t=out:st={total-3.2}:d=3', '-codec:a', 'libmp3lame', '-b:a', '160k', os.path.join(a.out, 'combo.mp3')], check=True)
mp3 = base64.b64encode(open(os.path.join(a.out, 'combo.mp3'), 'rb').read()).decode()
css, eng, sc = [open(os.path.join(assets, f)).read() for f in ('style.css', 'engine.js', 'scenes.js')]
label = f'Agents Rewind {year}'
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{label}</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body>
<div id="stage"></div><div id="ov"><b>▶ {label}</b><span>click to start · space = pause · click the bar to seek</span></div>
<audio id="aud" src="data:audio/mpeg;base64,{mp3}" preload="auto"></audio>
<script>const D={json.dumps(D, ensure_ascii=False)};</script><script>{eng}</script><script>{sc}</script>
<script>ENG.scenes=compact(comboScenes(D));setup({{label:{json.dumps(label)},clock:'REWIND {year}',bpm:{bpm},total:0}});start();</script></body></html>"""
open(os.path.join(a.out, 'combo.html'), 'w').write(html)
json.dump(D, open(os.path.join(a.out, 'data.json'), 'w'), indent=1)
json.dump(dict(seconds=round(total, 2)), open(os.path.join(a.out, 'meta.json'), 'w'))
print('built', os.path.join(a.out, 'combo.html'), f'{len(html)//1024} KB', 'seconds', round(total, 1), 'archetype', arch['name'])
