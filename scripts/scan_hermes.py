#!/usr/bin/env python3
"""Scan a Hermes Agent state.db (sqlite) into normalized stats. Skip this script if you do not run Hermes."""
import argparse, json, os, sqlite3

ap = argparse.ArgumentParser()
ap.add_argument('--db', default='~/.hermes/state.db')
ap.add_argument('--out', default='stats_hermes.json')
a = ap.parse_args()
db = sqlite3.connect(os.path.expanduser(a.db))
q = lambda s: db.execute(s).fetchall()
t = q("select count(*),sum(message_count),sum(tool_call_count),sum(input_tokens),sum(output_tokens),"
      "sum(cache_read_tokens),sum(reasoning_tokens),sum(api_call_count),"
      "sum(coalesce(actual_cost_usd,estimated_cost_usd,0)),min(started_at),max(started_at) from sessions")[0]
o = dict(agent='hermes', sessions=t[0], cron_sessions=q("select count(*) from sessions where source='cron'")[0][0],
         messages=t[1], tool_calls=t[2], tokens_in=t[3], tokens_out=t[4], cache_read=t[5], reasoning_tokens=t[6],
         api_calls=t[7], cost_usd=round(t[8] or 0), first=t[9], last=t[10])
o['tools'] = dict(q("select tool_name,count(*) from messages where tool_name is not null group by 1 order by 2 desc limit 30"))
o['months_sessions'] = dict(q("select strftime('%m',started_at,'unixepoch','localtime'),count(*) from sessions group by 1"))
HUMAN = "m.role='user' and s.source!='cron'"
o['hours'] = {int(h): n for h, n in q(f"select strftime('%H',m.timestamp,'unixepoch','localtime'),count(*) from messages m join sessions s on s.id=m.session_id where {HUMAN} group by 1")}
o['days'] = dict(q(f"select strftime('%Y-%m-%d',m.timestamp,'unixepoch','localtime'),count(*) from messages m join sessions s on s.id=m.session_id where {HUMAN} group by 1"))
o['models'] = [[m, n, s] for m, n, s in q("select model,count(*),sum(output_tokens) from sessions where model is not null group by 1 order by 2 desc limit 12")]
o['skill_loads'] = q("select count(*) from messages where tool_name='skill_view'")[0][0]
o['subagent_sessions'] = q("select count(*) from sessions where source='subagent'")[0][0]
o['top_day'] = q("select strftime('%Y-%m-%d',timestamp,'unixepoch','localtime'),count(*) c from messages group by 1 order by 2 desc limit 1")[0]
o['longest_session_days'] = round(q("select max(ended_at-started_at)/86400.0 from sessions where source!='cron' and ended_at is not null")[0][0] or 0)
json.dump(o, open(a.out, 'w'), indent=1)
print('hermes', o['sessions'], 'sessions ->', a.out)
