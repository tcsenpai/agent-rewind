#!/usr/bin/env python3
"""Scan Codex CLI sessions (~/.codex/sessions/<year>/**/*.jsonl) into normalized stats."""
import argparse, json, os, glob, collections as C

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='~/.codex/sessions')
ap.add_argument('--year', default='2026')
ap.add_argument('--out', default='stats_codex.json')
a = ap.parse_args()
T = C.Counter()
o = dict(agent='codex', sessions=0, prompts=0, tool_calls=0)
for f in glob.glob(os.path.expanduser(a.root) + f'/{a.year}/**/*.jsonl', recursive=True):
    o['sessions'] += 1
    for l in open(f, errors='ignore'):
        try:
            j = json.loads(l)
        except Exception:
            continue
        p = j.get('payload', {}) or {}
        if p.get('type') == 'message' and p.get('role') == 'user':
            o['prompts'] += 1
        if p.get('type') == 'function_call':
            T[p.get('name')] += 1
o['tool_calls'] = sum(T.values())
o['tools'] = dict(T.most_common(30))
json.dump(o, open(a.out, 'w'), indent=1)
print('codex', o['sessions'], 'sessions', o['tool_calls'], 'tool calls ->', a.out)
