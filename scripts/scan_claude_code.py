#!/usr/bin/env python3
"""Scan Claude Code transcripts (~/.claude/projects/**/*.jsonl) into normalized stats.

usage: scan_claude_code.py [--root ~/.claude/projects] [--root /other/machine/.claude/projects]
                           [--year 2026] [--out stats_claude.json]

Several --root = several machines. A transcript with the same relative path is counted once,
so synced copies (Syncthing/Unison/rsync) do not double the numbers."""
import argparse, json, os, glob, datetime, collections as C

ap = argparse.ArgumentParser()
ap.add_argument('--root', action='append', default=[])
ap.add_argument('--year', default=str(datetime.date.today().year))
ap.add_argument('--out', default='stats_claude.json')
a = ap.parse_args()
roots = [os.path.expanduser(r) for r in (a.root or ['~/.claude/projects'])]

o = dict(agent='claude-code', prompts=0, turns=0, tokens_in=0, tokens_out=0, cache_read=0,
         edits=0, subagent_msgs=0, first=None, last=None)
M, T, P, PT, MO, D, H, W, B, L = [C.Counter() for _ in range(10)]
S, seen = set(), set()
for root in roots:
    for f in glob.glob(root + '/**/*.jsonl', recursive=True):
        rel = os.path.relpath(f, root)
        if rel in seen:
            continue
        seen.add(rel)
        proj = rel.split(os.sep)[0]
        try:
            for line in open(f, errors='ignore'):
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                ts = d.get('timestamp')
                if not ts or not str(ts).startswith(a.year):
                    continue
                t, sid = d.get('type'), d.get('sessionId')
                if sid:
                    S.add(sid)
                if d.get('isSidechain'):
                    o['subagent_msgs'] += 1
                dt = datetime.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone()
                msg = d.get('message', {}) or {}
                if t == 'user' and not d.get('isSidechain') and isinstance(msg.get('content'), str):
                    o['prompts'] += 1
                    H[dt.hour] += 1; W[dt.weekday()] += 1
                    D[dt.strftime('%Y-%m-%d')] += 1; MO[dt.strftime('%m')] += 1
                if t == 'assistant':
                    o['turns'] += 1
                    u = msg.get('usage', {}) or {}
                    i, ou = u.get('input_tokens', 0) or 0, u.get('output_tokens', 0) or 0
                    o['tokens_in'] += i; o['tokens_out'] += ou
                    o['cache_read'] += u.get('cache_read_input_tokens', 0) or 0
                    PT[proj] += i + ou; P[proj] += 1
                    if msg.get('model'):
                        M[msg['model']] += 1
                    c = msg.get('content')
                    if isinstance(c, list):
                        for x in c:
                            if x.get('type') != 'tool_use':
                                continue
                            n = x.get('name'); T[n] += 1; inp = x.get('input') or {}
                            if n in ('Edit', 'Write', 'MultiEdit'):
                                o['edits'] += 1
                                e = os.path.splitext(inp.get('file_path', ''))[1]
                                if e:
                                    L[e] += 1
                            if n == 'Bash':
                                cmd = (inp.get('command') or '').split()
                                # first word only, and only if it looks like a program name (never env assignments / paths)
                                if cmd and cmd[0].replace('-', '').replace('.', '').replace('_', '').isalnum():
                                    B[cmd[0]] += 1
                if o['first'] is None or ts < o['first']:
                    o['first'] = ts
                if o['last'] is None or ts > o['last']:
                    o['last'] = ts
        except Exception:
            pass
o['sessions'] = len(S)
o['tool_calls'] = sum(T.values())
for k, v in dict(models=M, tools=T, projects_turns=P, projects_tokens=PT, months=MO, hours=H,
                 weekdays=W, bash=B, langs=L).items():
    o[k] = {str(x): y for x, y in v.most_common(60)}
o['days'] = dict(D)
json.dump(o, open(a.out, 'w'), indent=1)
print('claude-code', a.year, 'turns', o['turns'], 'prompts', o['prompts'], 'sessions', o['sessions'], '->', a.out)
