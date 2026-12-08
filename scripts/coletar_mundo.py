"""Importação manual das 22 ligas. Requer beautifulsoup4. Saída em work/mundo; revisar antes de aplicar."""
import sys,pathlib,json,re,urllib.request,time,datetime,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent.parent
from bs4 import BeautifulSoup
CACHE=ROOT/'work/mundo';CACHE.mkdir(exist_ok=True)
LEAGUES=[('GB1','Premier League','Inglaterra','Europa'),('ES1','LaLiga','Espanha','Europa'),('IT1','Serie A','Itália','Europa'),('L1','Bundesliga','Alemanha','Europa'),('FR1','Ligue 1','França','Europa'),('PO1','Liga Portugal','Portugal','Europa'),('NL1','Eredivisie','Holanda','Europa'),('TR1','Süper Lig','Turquia','Europa'),('MLS1','MLS','Estados Unidos / Canadá','América do Norte'),('MEXA','Liga MX','México','América do Norte'),('SA1','Saudi Pro League','Arábia Saudita','Ásia'),('BRA1','Brasileirão Série A','Brasil','América do Sul'),('BRA2','Brasileirão Série B','Brasil','América do Sul'),('ARGC','Liga Profesional','Argentina','América do Sul'),('BO1A','División Profesional','Bolívia','América do Sul'),('CLPD','Liga de Primera','Chile','América do Sul'),('COL1','Liga DIMAYOR','Colômbia','América do Sul'),('EC1N','LigaPro','Equador','América do Sul'),('PR1C','Primera División','Paraguai','América do Sul'),('TDeC','Liga 1','Peru','América do Sul'),('URUC','Liga AUF','Uruguai','América do Sul'),('VZ1C','Liga FUTVE','Venezuela','América do Sul')]
LINKS={}
for region in ['amerika','europa','asien']:
    index_path=CACHE/f'index_{region}.html'
    if not index_path.exists():
        req=urllib.request.Request('https://www.transfermarkt.com/wettbewerbe/'+region,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=35) as response:index_path.write_text(response.read().decode('utf-8'),encoding='utf-8')
    soup=BeautifulSoup(index_path.read_text(encoding='utf-8'),'html.parser')
    for a in soup.select('a[href*="/startseite/wettbewerb/"]'):
        code=a['href'].split('/wettbewerb/')[1].split('/')[0];LINKS[code]='https://www.transfermarkt.com'+a['href']
LINKS['BRA2']='https://www.transfermarkt.com/serie-b/startseite/wettbewerb/BRA2'
def eur(text):
    text=text.strip().replace('€','').replace(',','').replace(' ','')
    if text in ('-',''):return None
    m=re.fullmatch(r'([\d.]+)([BMK bmk]?)',text)
    if not m:raise ValueError(text)
    return round(float(m[1])*{'':1,'b':10**9,'m':10**6,'k':1000}[m[2].lower()])
def fetch(url,path):
    meta=path.with_suffix('.meta.json')
    if path.exists() and meta.exists():return path.read_text(encoding='utf-8'),json.loads(meta.read_text(encoding='utf-8'))
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as r:html=r.read().decode('utf-8')
            if '<table' not in html or 'grid-view' not in html:raise ValueError('Conteúdo de tabela ausente')
            metadata={'source_url':url,'fetched_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
            path.write_text(html,encoding='utf-8');meta.write_text(json.dumps(metadata),encoding='utf-8');return html,metadata
        except Exception:
            if attempt:raise
            time.sleep(3)
def league(spec):
    code,name,country,region=spec
    h,meta=fetch(LINKS[code],CACHE/f'league_{code}.html');s=BeautifulSoup(h,'html.parser')
    selected=s.select_one('select[name="saison_id"] option[selected]')
    season=selected.get_text(' ',strip=True) if selected else s.title.get_text(' ',strip=True)
    clubs=[]
    for row in s.select('table.items > tbody > tr'):
        a=row.select_one('td.hauptlink a[href*="/startseite/verein/"]')
        if not a:continue
        tid=re.search(r'/verein/(\d+)',a['href'])[1]
        clubs.append({'id':'tm:'+tid,'transfermarkt_id':tid,'name':a.get_text(' ',strip=True),'league_id':code,'logo_url':row.select_one('img')['src'] if row.select_one('img') else None})
    assert len(clubs)>=10,(code,len(clubs))
    assert len({c['id'] for c in clubs})==len(clubs)
    return {'id':code,'name':name,'country':country,'region':region,'season':season,**meta,'clubs':clubs}
def squad(club):
    tid=club['transfermarkt_id'];path=CACHE/f'club_{tid}.html'
    old=ROOT/f'work/transfermarkt/{tid}.html';oldmeta=ROOT/f'work/transfermarkt/{tid}.meta.json'
    if old.exists() and not path.exists():
        path.write_text(old.read_text(encoding='utf-8'),encoding='utf-8');path.with_suffix('.meta.json').write_text(oldmeta.read_text(encoding='utf-8'),encoding='utf-8')
    h,meta=fetch(f'https://www.transfermarkt.com/club/kader/verein/{tid}/plus/1',path);s=BeautifulSoup(h,'html.parser')
    total=s.select_one('a.data-header__market-value-wrapper')
    value=eur(total.get_text(' ',strip=True).split('Total market value')[0]) if total else None
    players=[]
    for row in s.select('table.items > tbody > tr.odd,table.items > tbody > tr.even'):
        a=row.select_one('td.hauptlink a[href*="/profil/spieler/"]')
        if not a:continue
        pid=re.search(r'/spieler/(\d+)',a['href'])[1]
        market=row.select_one('td.rechts.hauptlink a[href*="/marktwertverlauf/"]')
        cells=row.find_all('td',recursive=False);born=re.search(r'(\d{2})/(\d{2})/(\d{4})',cells[2].get_text())
        flags=cells[3].select('img.flaggenrahmen')
        players.append({'id':'tm:'+pid,'transfermarkt_id':pid,'name':a.get_text(' ',strip=True),'date_of_birth':f'{born[3]}-{born[2]}-{born[1]}' if born else None,
            'position_detail':row.select_one('table.inline-table').find_all('tr')[-1].get_text(' ',strip=True),
            'nationality':', '.join(f.get('title','') for f in flags),'market_value_eur':eur(market.get_text(' ',strip=True)) if market else None,
            'image_url':(row.select_one('img.bilderrahmen-fixed').get('data-src') or row.select_one('img.bilderrahmen-fixed').get('src')) if row.select_one('img.bilderrahmen-fixed') else None,'profile_url':'https://www.transfermarkt.com'+a['href'],'market_value_url':'https://www.transfermarkt.com'+market['href'] if market else None})
    assert len(players)>=11,(tid,len(players))
    assert len({p['id'] for p in players})==len(players)
    return {**club,**meta,'published_squad_value_eur':value,'players':players}
def main():
    catalog=[];errors=[]
    for spec in LEAGUES:
        try:l=league(spec);catalog.append(l);print('LEAGUE',l['id'],l['season'],len(l['clubs']),flush=True)
        except Exception as e:errors.append({'league':spec[0],'error':str(e)});print('LEAGUE_ERROR',spec[0],str(e),flush=True)
        time.sleep(.3)
    (CACHE/'leagues.json').write_text(json.dumps({'leagues':catalog,'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
    assert not errors,errors
    clubs=[c for l in catalog for c in l['clubs']]
    assert len({c['id'] for c in clubs})==len(clubs),'Clube presente em duas ligas; revisar edições'
    results=[];failed=[]
    # Duas consultas simultâneas no máximo, com intervalo entre os lotes.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for start in range(0,len(clubs),2):
            jobs=[(c,pool.submit(squad,c)) for c in clubs[start:start+2]]
            for c,job in jobs:
                try:
                    result=job.result();results.append(result);print('CLUB',len(results),'/',len(clubs),c['name'].encode('ascii','replace').decode(),len(result['players']),flush=True)
                except Exception as e:failed.append({'club':c,'error':str(e)});print('CLUB_ERROR',c['id'],str(e),flush=True)
            (CACHE/'snapshot.json').write_text(json.dumps({'leagues':[{k:v for k,v in l.items() if k!='clubs'} for l in catalog],'clubs':results,'errors':failed},ensure_ascii=False,indent=2),encoding='utf-8')
            time.sleep(.6)
    assert not failed,failed
    print('COMPLETE',len(catalog),len(results),sum(len(c['players']) for c in results),flush=True)
if __name__=='__main__':main()
