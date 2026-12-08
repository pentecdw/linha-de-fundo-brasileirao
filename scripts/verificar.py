"""Verifica integridade da base distribuída e referências estáticas locais."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parent.parent
text=(root/'assets/data.js').read_text(encoding='utf-8')
data=json.loads(text.removeprefix('window.BRASILEIRAO_DATA = ').strip().removesuffix(';'))
teams={t['id'] for t in data['teams']}
players=data['players']
assert len(teams)==20
assert len({p['id'] for p in players})==len(players)
assert data['currency']=='EUR'
assert all(p['team_id'] in teams for p in players)
assert all(any(p['team_id']==t for p in players) for t in teams)
valued=[p for p in players if p['initial_value_eur'] is not None]
pending=[p for p in players if p['initial_value_eur'] is None]
assert data['schema_version']==2
assert all(45<=p['overall']<=90 and p['overall']<=p['potential']<=94 for p in valued)
assert all(p['overall'] is None and p['potential'] is None and not p['attributes'] for p in pending)
assert all(1<=v<=99 for p in players for v in p['attributes'].values())
source=json.loads((root/'assets/market-values.json').read_text(encoding='utf-8'))
tmplayers={p['id']:p for c in source['clubs'] for p in c['players']}
assert len({p['transfermarkt_id'] for p in valued})==len(valued), 'Identidade TM duplicada'
assert all(p['initial_value_eur']==tmplayers[p['transfermarkt_id']]['market_value_eur'] for p in valued)
assert all(p['market_value_source']=='Transfermarkt' and p['market_value_url'].startswith('https://www.transfermarkt.com/') for p in valued)
assert data['valuation_coverage']=={'confirmed':len(valued),'unavailable':len(pending)}
tmclubs={c['espn_team_id']:c for c in source['clubs']}
assert all(t['published_squad_value_eur']==tmclubs[t['id']]['published_squad_value_eur'] for t in data['teams'])
# Regressão: o valor dos clubes deve vir da fonte, e não do antigo modelo de OVR.
assert tmclubs['espn:819']['published_squad_value_eur'] > tmclubs['espn:3456']['published_squad_value_eur']*3
from reavaliar import rating
assert rating(1000000,26,'M')==65 and rating(10000000,26,'M')==80
assert rating(None,26,'M') is None
assert rating(10000000,33,'G')>=rating(10000000,26,'G')
html=(root/'index.html').read_text(encoding='utf-8')
for path in re.findall(r'(?:src|href)="(assets/[^"#]+)"',html):
    assert (root/path.split('?',1)[0]).is_file(),path
ids=re.findall(r'\bid="([^"]+)"',html)
assert len(ids)==len(set(ids)), 'IDs HTML duplicados'
for id in re.findall(r"\$\('([^']+)'\)",(root/'assets/app.js').read_text(encoding='utf-8')):
    assert id in ids, id
print(f'OK: {len(teams)} clubes, {len(players)} jogadores; {len(valued)} valores iguais à fonte, {len(pending)} pendentes sem preços/OVRs fictícios; modelo v2 e referências válidos.')
