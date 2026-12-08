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
assert all(1<=p['overall']<=p['potential']<=99 for p in players)
assert all(1<=v<=99 for p in players for v in p['attributes'].values())
assert all(p['initial_value_eur']>=50000 and p['initial_value_eur']%25000==0 for p in players)
html=(root/'index.html').read_text(encoding='utf-8')
for path in re.findall(r'(?:src|href)="(assets/[^"#]+)"',html):
    assert (root/path).is_file(),path
ids=re.findall(r'\bid="([^"]+)"',html)
assert len(ids)==len(set(ids)), 'IDs HTML duplicados'
for id in re.findall(r"\$\('([^']+)'\)",(root/'assets/app.js').read_text(encoding='utf-8')):
    assert id in ids, id
print(f'OK: {len(teams)} clubes, {len(players)} jogadores, vínculos, notas, EUR e referências estáticas válidos.')
