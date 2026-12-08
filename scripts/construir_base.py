"""Normaliza o snapshot mundial TM; não acessa a rede nem altera valores da fonte."""
import json,math,datetime,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def rating(value,age,pos):
    if value is None or value<=0:return None
    maturity=30 if pos=='G' else 28
    age=age if age is not None else maturity
    adjustment=min(8,max(0,age-maturity)*.6)-min(3,max(0,23-age)*.4)
    return max(40,min(95,round(67+12*math.log10(value/1000000)+adjustment)))
def attributes(ovr,age,pos):
    if ovr is None:return {}
    clamp=lambda x:max(1,min(99,round(x)))
    if pos=='G':return {'reflexos':clamp(ovr+2),'posicionamento':ovr,'manejo':clamp(ovr-1),'reposicao':clamp(ovr-3)}
    return {'ritmo':clamp(ovr+3-max(0,(age or 26)-29)*1.2),'finalizacao':clamp(ovr+(5 if pos=='F' else -15 if pos=='D' else -2)),
            'passe':clamp(ovr+(3 if pos=='M' else -2)),'drible':clamp(ovr+(2 if pos=='F' else -8 if pos=='D' else 1)),
            'defesa':clamp(ovr+(6 if pos=='D' else -23 if pos=='F' else -5)),'fisico':clamp(ovr+(3 if pos=='D' else 0))}
def position(detail):
    if detail=='Goalkeeper':return 'G'
    if detail in ['Centre-Back','Left-Back','Right-Back','Defender','Sweeper']:return 'D'
    if detail in ['Centre-Forward','Second Striker','Left Winger','Right Winger','Attack','Striker']:return 'F'
    if detail in ['Defensive Midfield','Central Midfield','Attacking Midfield','Left Midfield','Right Midfield','Midfield','Midfielder']:return 'M'
    return '?'
def main():
    source=json.loads((ROOT/'assets/market-values.json').read_text(encoding='utf-8'))
    assert len(source['leagues'])==22 and not source.get('errors'), 'Snapshot incompleto'
    date=datetime.date.fromisoformat(max(c['fetched_at_utc'] for c in source['clubs'])[:10])
    teams=[];players={};memberships=collections.defaultdict(list)
    for c in source['clubs']:
        teams.append({'id':c['id'],'transfermarkt_id':c['transfermarkt_id'],'name':c['name'],'league_id':c['league_id'],
                      'published_squad_value_eur':c['published_squad_value_eur'],'market_value_source_url':c['source_url'],
                      'market_value_fetched_at_utc':c['fetched_at_utc'],'source_squad_size':len(c['players']),'logo_url':c.get('logo_url')})
        for p in c['players']:
            born=datetime.date.fromisoformat(p['date_of_birth']) if p['date_of_birth'] else None
            age=date.year-born.year-((date.month,date.day)<(born.month,born.day)) if born else None
            pos=position(p['position_detail']);value=p['market_value_eur'];ovr=rating(value,age,pos)
            record={'id':p['id'],'transfermarkt_id':p['transfermarkt_id'],'name':p['name'],'date_of_birth':p['date_of_birth'],
                    'age_at_import':age,'nationality':p['nationality'],'position':pos,'position_name':p['position_detail'],
                    'team_id':c['id'],'overall':ovr,'potential':min(97,round(ovr+max(0,min(10,(27-(age or 27))*1.1)))) if ovr is not None else None,
                    'attributes':attributes(ovr,age,pos),'initial_value_eur':value,'market_value_source':'Transfermarkt' if value is not None else None,
                    'market_value_status':'confirmed' if value is not None else 'unavailable','transfermarkt_url':p['profile_url'],
                    'market_value_url':p['market_value_url'],'market_value_fetched_at_utc':c['fetched_at_utc'],
                    'rating_kind':'global_market_proxy_v3' if ovr is not None else 'pending_market_value','rating_source_url':None,
                    'rating_source_label':'Estimativa global v3' if ovr is not None else 'Pendente','stats':{},'image_url':p.get('image_url')}
            if p['id'] not in players:players[p['id']]=record
            else:
                # Valor divergente em vínculos simultâneos não é confirmado silenciosamente.
                previous=players[p['id']]
                if previous['initial_value_eur']!=value:
                    previous.update({'initial_value_eur':None,'overall':None,'potential':None,'attributes':{},'market_value_status':'source_conflict','market_value_source':None,'rating_kind':'pending_market_value','rating_source_label':'Pendente'})
            memberships[p['id']].append(c['id'])
    for pid,p in players.items():
        p['source_team_ids']=memberships[pid];p['roster_conflict']=len(memberships[pid])>1
        if p['roster_conflict']:p['team_id']=None
    overrides=json.loads((ROOT/'assets/ratings-overrides.json').read_text(encoding='utf-8'))
    for o in overrides.get('players',[]):
        assert o['source_url'].startswith('https://') and o['card_type']=='base'
        p=players[o['player_id']];p['overall']=o['overall'];p['attributes']=o['attributes'];p['rating_kind']='base_card_reference'
        p['rating_source_url']=o['source_url'];p['rating_source_label']=o['source'];p['potential']=max(p['overall'],p['potential'] or p['overall'])
    league_ids={l['id'] for l in source['leagues']}
    assert {c['league_id'] for c in teams}==league_ids
    assert all(p['position']!='?' for p in players.values()), 'Posição desconhecida; revisar fonte'
    data={'schema_version':3,'base_id':'world-2026-'+str(date),'fetched_at_utc':max(c['fetched_at_utc'] for c in source['clubs']),
          'valuation_checked_at_utc':max(c['fetched_at_utc'] for c in source['clubs']),'currency':'EUR','competition':'Base mundial de clubes',
          'leagues':source['leagues'],'teams':teams,'players':list(players.values()),'rating_model':'global_market_proxy_v3',
          'valuation_coverage':{'confirmed':sum(p['initial_value_eur'] is not None for p in players.values()),'unavailable':sum(p['initial_value_eur'] is None for p in players.values())},
          'rating_coverage':dict(collections.Counter(p['rating_kind'] for p in players.values())),
          'unresolved_player_ids':[p['id'] for p in players.values() if p['roster_conflict']]}
    (ROOT/'assets/data.js').write_text('window.BRASILEIRAO_DATA = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    print(json.dumps({'leagues':len(league_ids),'clubs':len(teams),'players':len(players),'values':data['valuation_coverage'],'ratings':data['rating_coverage'],'roster_conflicts':len(data['unresolved_player_ids'])}))
if __name__=='__main__':main()
