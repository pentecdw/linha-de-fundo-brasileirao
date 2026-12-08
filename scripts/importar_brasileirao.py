"""Importa apenas bra.1 da API pública não oficial/documentada da ESPN. Python 3, sem dependências."""
import json, math, datetime, pathlib, urllib.request, time, zipfile

OUT = pathlib.Path(__file__).resolve().parent
BASE = 'https://site.api.espn.com/apis/site/v2/sports/soccer/bra.1'
def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=40) as response:
                return json.load(response)
        except Exception:
            if attempt == 2: raise
            time.sleep(1)
def clamp(n): return max(1, min(99, round(n)))
def build():
    fetched = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rawteams = get(BASE+'/teams?limit=100')['sports'][0]['leagues'][0]['teams']
    teams, players, raw, memberships = [], {}, {}, []
    for item in rawteams:
        team = item['team']; tid = str(team['id'])
        url = BASE+'/teams/'+tid+'/roster'
        roster = get(url); raw[tid] = roster
        teams.append({'id': 'espn:'+tid, 'name': team['displayName'], 'source_url': url,
                      'season': roster.get('season', {}).get('year')})
        for a in roster.get('athletes', []):
            pid = 'espn:'+str(a['id'])
            stats = {s['name']: s.get('value', 0) for c in a.get('statistics', {}).get('splits', {}).get('categories', []) for s in c.get('stats', [])}
            apps = stats.get('appearances', 0); goals = stats.get('totalGoals', 0); assists = stats.get('goalAssists', 0)
            pos = a.get('position', {}).get('abbreviation', '?')
            age = a.get('age'); effective_age = age if age is not None else 26
            # Estimativas conservadoras: regularidade + produção por partida com amostra suavizada.
            regularity = min(apps, 38)/38
            production = min(1, (goals+0.8*assists)/(apps+8))
            base = 60+14*regularity
            if pos == 'G':
                saves = stats.get('saves', 0); conceded = stats.get('goalsConceded', 0)
                performance = (saves/(saves+conceded) if saves+conceded else .65)
                base += max(-3, min(6, (performance-.65)*25))*min(1,apps/15)
                attrs = {'reflexos':clamp(base+2), 'posicionamento':clamp(base), 'manejo':clamp(base-1), 'reposicao':clamp(base-3)}
            else:
                base += production*(14 if pos in ('F','FW','ST') else 9)
                defender = pos in ('D','DF','CB','LB','RB'); forward = pos in ('F','FW','ST')
                attrs = {'ritmo':clamp(base+3-max(0,effective_age-29)*1.2),
                         'finalizacao':clamp(base+(5 if forward else -15 if defender else -2)+min(6,production*8)),
                         'passe':clamp(base+(3 if not defender and not forward else -2)),
                         'drible':clamp(base+(2 if forward else -8 if defender else 1)),
                         'defesa':clamp(base+(6 if defender else -23 if forward else -5)),
                         'fisico':clamp(base+(3 if defender else 0))}
            overall = clamp(base)
            potential = min(88,overall+max(0, min(12,(27-effective_age)*1.2)))
            age_factor = 1.6 if effective_age<=21 else 1.3 if effective_age<=24 else 1 if effective_age<=28 else .7 if effective_age<=31 else .4 if effective_age<=34 else .2
            value = max(50000,round((250000*2**((overall-60)/5)*age_factor)/25000)*25000)
            record = {'id':pid,'name':a.get('displayName',a.get('fullName')), 'date_of_birth':a.get('dateOfBirth'), 'age_at_import':age,
                      'nationality':a.get('citizenship'), 'position':pos,'position_name':a.get('position',{}).get('displayName'),
                      'overall':overall,'potential':round(potential),'attributes':attrs,'initial_value_eur':value,
                      'rating_kind':'game_estimate_v1','rating_confidence':'low' if apps<10 else 'medium',
                      'stats':stats,'source_url':url}
            # A API pode listar o mesmo atleta em dois clubes; preservar vínculos para revisão.
            players.setdefault(pid,record)
            memberships.append({'team_id':'espn:'+tid,'player_id':pid,'appearances':apps})
        print(team['displayName'].encode('ascii','replace').decode(),len(roster.get('athletes',[])))
    counts = {}
    for m in memberships: counts[m['player_id']] = counts.get(m['player_id'],0)+1
    conflicts = sorted(p for p,c in counts.items() if c>1)
    for p in players.values():
        candidates = [m for m in memberships if m['player_id']==p['id']]
        p['team_id'] = candidates[0]['team_id'] if len(candidates)==1 else None
        p['roster_conflict'] = len(candidates)>1
    result = {'schema_version':1,'base_id':'bra-serie-a-2026-'+fetched[:10], 'fetched_at_utc':fetched,'currency':'EUR',
              'competition':'Brasileirao Serie A','source':'ESPN public endpoint; no availability guarantee',
              'roster_status':'provider snapshot, not independently verified registrations',
              'teams':teams,'players':list(players.values()),'source_memberships':memberships,'unresolved_player_ids':conflicts}
    assert len(teams)==20, 'Quantidade inesperada de clubes'
    assert all(any(m['team_id']==t['id'] for m in memberships) for t in teams), 'Elenco vazio'
    assert all(1<=p['overall']<=99 and p['initial_value_eur']>=0 for p in players.values())
    for filename,data in [('brasileirao_base.json',result),('espn_elencos_originais.json',{'fetched_at_utc':fetched,'rosters':raw})]:
        (OUT/filename).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('TOTAL',len(teams),len(players),'CONFLITOS',len(conflicts))
if __name__=='__main__': build()
