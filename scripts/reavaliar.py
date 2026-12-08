"""Aplica o snapshot revisado de valores TM e o modelo de OVR de mercado v2.
Sem acesso à rede. Dados da fonte em assets/market-values.json.
"""
import json,math,re,unicodedata,datetime,difflib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def norm(s):return re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
def dob(p):return (p.get('date_of_birth') or '')[:10]
def compatible(p,q):return not dob(p) or not dob(q) or dob(p)==dob(q)
def match(p,rows):
    exact=[q for q in rows if norm(q['name'])==norm(p['name']) and compatible(p,q)]
    if len(exact)==1:return exact[0],'name_and_club'
    born=[q for q in rows if dob(p) and dob(q)==dob(p)]
    if len(born)==1:
        q=born[0]
        shared=set(norm(q['name']).split())&set(norm(p['name']).split())
        if shared or difflib.SequenceMatcher(None,norm(q['name']),norm(p['name'])).ratio()>.45:
            return q,'birth_date_and_name'
    return None,None
def rating(value,age,pos):
    if value is None or value<=0:return None
    maturity=30 if pos=='G' else 28
    age=age if age is not None else maturity
    adjustment=min(6,max(0,age-maturity)*.6)-min(3,max(0,23-age)*.4)
    return max(45,min(90,round(65+15*math.log10(value/1000000)+adjustment)))
def attributes(overall,age,pos):
    clamp=lambda n:max(1,min(99,round(n)))
    if overall is None:return {}
    if pos=='G':return {'reflexos':clamp(overall+2),'posicionamento':overall,'manejo':clamp(overall-1),'reposicao':clamp(overall-3)}
    defender=pos=='D';forward=pos=='F'
    return {'ritmo':clamp(overall+3-max(0,(age or 26)-29)*1.2),'finalizacao':clamp(overall+(5 if forward else -15 if defender else -2)),
            'passe':clamp(overall+(3 if pos=='M' else -2)), 'drible':clamp(overall+(2 if forward else -8 if defender else 1)),
            'defesa':clamp(overall+(6 if defender else -23 if forward else -5)),'fisico':clamp(overall+(3 if defender else 0))}
def main():
    raw=(ROOT/'assets/data.js').read_text(encoding='utf-8')
    data=json.loads(raw.removeprefix('window.BRASILEIRAO_DATA = ').strip().removesuffix(';'))
    source=json.loads((ROOT/'assets/market-values.json').read_text(encoding='utf-8'))
    clubs={c['espn_team_id']:c for c in source['clubs']}
    allrows=[{**p,'espn_team_id':c['espn_team_id'],'club_source_url':c['source_url'],'fetched_at_utc':c['fetched_at_utc']} for c in source['clubs'] for p in c['players']]
    unmatched=[];matches=[]
    for p in data['players']:
        own=[q for q in allrows if q['espn_team_id']==p['team_id']]
        q,method=match(p,own)
        if q is None:
            # Fora do clube exigir nome completo normalizado E nascimento iguais.
            exact=[x for x in allrows if norm(x['name'])==norm(p['name']) and dob(p) and dob(x)==dob(p)]
            if len(exact)==1:q,method=exact[0],'other_club_exact_name_and_birth_date'
        value=q.get('market_value_eur') if q else None
        # Sem valor confirmado: apagar o preço e OVR artificiais antigos.
        p['initial_value_eur']=value
        p['market_value_source']='Transfermarkt' if value is not None else None
        p['market_value_status']='confirmed' if value is not None else 'unavailable'
        p['transfermarkt_id']=q['id'] if q else None
        p['transfermarkt_url']=q['profile_url'] if q else None
        p['market_value_url']=q['market_value_url'] if q else None
        p['market_value_fetched_at_utc']=q['fetched_at_utc'] if q else None
        p['market_value_match_method']=method
        p['transfermarkt_team_id']=q['espn_team_id'] if q else None
        p['overall']=rating(value,p['age_at_import'],p['position'])
        p['potential']=min(94,round(p['overall']+max(0,min(10,(27-(p['age_at_import'] or 27))*1.1)))) if p['overall'] is not None else None
        p['attributes']=attributes(p['overall'],p['age_at_import'],p['position'])
        p['rating_kind']='market_value_proxy_v2' if p['overall'] is not None else 'pending_market_value'
        p['rating_confidence']='market_proxy' if p['overall'] is not None else 'unavailable'
        if q:matches.append({'espn_id':p['id'],'espn_name':p['name'],'tm_name':q['name'],'tm_id':q['id'],'method':method,'value_eur':value})
        else:
            candidates=sorted(own,key=lambda x:difflib.SequenceMatcher(None,norm(p['name']),norm(x['name'])).ratio(),reverse=True)[:2]
            unmatched.append({'id':p['id'],'name':p['name'],'team':p['team_id'],'dob':dob(p),'candidates':[{'name':x['name'],'dob':dob(x),'id':x['id']} for x in candidates]})
    for t in data['teams']:
        c=clubs[t['id']]
        t['transfermarkt_id']=c['transfermarkt_team_id'];t['market_value_source_url']=c['source_url']
        t['published_squad_value_eur']=c['published_squad_value_eur'];t['market_value_fetched_at_utc']=c['fetched_at_utc']
        t['transfermarkt_squad_size']=len(c['players'])
    data['schema_version']=2;data['valuation_model']='transfermarkt_snapshot';data['rating_model']='market_value_proxy_v2'
    data['valuation_checked_at_utc']=max(c['fetched_at_utc'] for c in source['clubs'])
    data['valuation_coverage']={'confirmed':sum(p['initial_value_eur'] is not None for p in data['players']),'unavailable':sum(p['initial_value_eur'] is None for p in data['players'])}
    (ROOT/'assets/data.js').write_text('window.BRASILEIRAO_DATA = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    report={'coverage':data['valuation_coverage'],'matches':matches,'unmatched':unmatched}
    (ROOT/'scripts/correspondencias.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'coverage':data['valuation_coverage'],'rating_model':data['rating_model']}))
if __name__=='__main__':main()
