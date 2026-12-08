"""Valida a base mundial, fontes, identidades e referências do explorador."""
import json,re,collections
from pathlib import Path
from construir_base import rating
root=Path(__file__).resolve().parent.parent
raw=(root/'assets/data.js').read_text(encoding='utf-8')
data=json.loads(raw.removeprefix('window.BRASILEIRAO_DATA = ').strip().removesuffix(';'))
source=json.loads((root/'assets/market-values.json').read_text(encoding='utf-8'))
assert data['schema_version']==3 and data['currency']=='EUR'
expected={'GB1','ES1','IT1','L1','FR1','PO1','NL1','TR1','MLS1','MEXA','SA1','BRA1','BRA2','ARGC','BO1A','CLPD','COL1','EC1N','PR1C','TDeC','URUC','VZ1C'}
assert {l['id'] for l in data['leagues']}==expected
teams={t['id']:t for t in data['teams']};players={p['id']:p for p in data['players']}
assert len(teams)==len(data['teams']) and len(players)==len(data['players'])
assert {t['league_id'] for t in teams.values()}==expected
assert all(l['season'] and l['source_url'].startswith('https://www.transfermarkt.com/') for l in data['leagues'])
counts=collections.Counter()
for p in players.values():
 assert p['source_team_ids'] and all(t in teams for t in p['source_team_ids'])
 assert p['team_id'] is None if p['roster_conflict'] else p['team_id'] in teams
 for t in p['source_team_ids']:counts[t]+=1
 if p['overall'] is not None:
  assert 40<=p['overall']<=95 and p['overall']<=p['potential']<=97
  assert all(1<=a<=99 for a in p['attributes'].values())
 else:assert p['potential'] is None and p['attributes']=={}
 if p['initial_value_eur'] is not None:
  assert p['initial_value_eur']>0 and p['market_value_source']=='Transfermarkt'
  assert p['market_value_url'].startswith('https://www.transfermarkt.com/')
assert all(counts[t['id']]==t['source_squad_size'] for t in teams.values())
for c in source['clubs']:
 assert teams[c['id']]['published_squad_value_eur']==c['published_squad_value_eur']
 for p in c['players']:
  actual=players[p['id']]
  if actual['market_value_status']!='source_conflict':assert actual['initial_value_eur']==p['market_value_eur']
assert data['valuation_coverage']['confirmed']==sum(p['initial_value_eur'] is not None for p in players.values())
assert rating(None,25,'M') is None
assert rating(1000000,26,'M')==67 and rating(100000000,26,'M')==91
assert rating(10000000,26,'M')<rating(100000000,26,'M')
html=(root/'index.html').read_text(encoding='utf-8')
for path in re.findall(r'(?:src|href)="(assets/[^"#]+)"',html):assert (root/path.split('?',1)[0]).is_file(),path
ids=re.findall(r'\bid="([^"]+)"',html);assert len(ids)==len(set(ids))
for id in re.findall(r"\$\('([^']+)'\)",(root/'assets/app.js').read_text(encoding='utf-8')):assert id in ids,id
print('OK:',len(expected),'ligas,',len(teams),'clubes,',len(players),'jogadores; valores iguais à fonte, vínculos e modelo global válidos.')
