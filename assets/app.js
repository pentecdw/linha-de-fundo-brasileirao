(() => {
  'use strict';
  const data = window.BRASILEIRAO_DATA;
  const $ = id => document.getElementById(id);
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const normalize = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const number = new Intl.NumberFormat('pt-BR');
  const fullMoney = new Intl.NumberFormat('pt-BR', {style:'currency', currency:'EUR', maximumFractionDigits:0});
  const money = value => value==null?'Não confirmado':'€ '+(value/1e6).toLocaleString('pt-BR',{maximumFractionDigits:6})+' mi';
  const position = {G:'GOL', D:'DEF', M:'MEI', F:'ATA'};
  const positionLabel = {G:'Goleiro',D:'Defensor',M:'Meio-campista',F:'Atacante'};
  const colors = {'3458':'#e88989','7632':'#dce1d5','9967':'#81b8e5','6086':'#dce1d5','9318':'#8dd2a0','874':'#e3dfd0','3456':'#91c99c','2022':'#8baef0','819':'#ef8e86','3445':'#cda3b0','6273':'#8ac3e7','1936':'#ed9896','9169':'#dcce83','2029':'#99cda3','6079':'#e7b59e','4936':'#9baed9','2674':'#e3e4d7','2026':'#e5a49c','3454':'#e1dfd1','3457':'#e4938f'};
  const initials = {'3458':'CAP','7632':'CAM','9967':'BAH','6086':'BOT','9318':'CHA','874':'COR','3456':'CFC','2022':'CRU','819':'FLA','3445':'FLU','6273':'GRE','1936':'INT','9169':'MIR','2029':'PAL','6079':'RBB','4936':'REM','2674':'SAN','2026':'SAO','3454':'VAS','3457':'VIT'};
  const leagueMap = new Map(data.leagues.map(l=>[l.id,l]));
  const leagueMatches = t => (!state.league || t.league_id===state.league) && (!state.region || leagueMap.get(t.league_id)?.region===state.region) && (!state.country || leagueMap.get(t.league_id)?.country===state.country);
  const teams = data.teams.map(t => {
    const squad = data.players.filter(p => p.source_team_ids.includes(t.id));
    const rated = squad.filter(p=>Number.isFinite(p.overall));
    const top = [...rated].sort((a,b) => b.overall - a.overall).slice(0,11);
    const ages = squad.filter(p => Number.isFinite(p.age_at_import));
    return {...t, squad, ratedCount:rated.length, overall:top.length ? top.reduce((n,p) => n+p.overall,0)/top.length : null, value:t.published_squad_value_eur, knownValue:squad.reduce((n,p)=>n+(p.initial_value_eur||0),0), age:ages.length ? ages.reduce((n,p)=>n+p.age_at_import,0)/ages.length : null};
  });
  const teamMap = new Map(teams.map(t=>[t.id,t]));
  const playerMap = new Map(data.players.map(p=>[p.id,p]));
  const state = {view:'clubes', query:'', team:'', position:'', sort:'overall', page:1, league:'', region:'', country:''};
  const pageSize = 40;
  const badge = (ovr, label = '') => ovr == null ? '<span class="ovr low" aria-label="Overall pendente">—</span>' : `<span class="ovr ${ovr>=78?'high':ovr<68?'low':''}"${label?` aria-label="${esc(label)}"`:''}>${Math.round(ovr)}</span>`;
  const photo=p=>p.image_url?`<img class="scout-player-photo" src="${esc(p.image_url)}" alt="${esc(p.name)}" loading="lazy" referrerpolicy="no-referrer">`:'';
  document.addEventListener('error',e=>{if(e.target instanceof HTMLImageElement){const x=document.createElement('span');x.className='image-initials';x.textContent=e.target.alt.split(/\s+/).map(w=>w[0]).join('').slice(0,3);e.target.replaceWith(x);}},true);
  function monogram(team) {
    const id = team.id.split(':')[1];
    if(team.logo_url)return `<span class="club-monogram has-image"><img src="${esc(team.logo_url)}" alt="${esc(team.name)}" loading="lazy" referrerpolicy="no-referrer"></span>`;
    return `<span class="club-monogram" style="--club-color:${colors[id]||'#cef783'};--club-bg:${colors[id]||'#cef783'}12" aria-hidden="true">${esc(team.name.split(/\s+/).map(w=>w[0]).join('').slice(0,3).toUpperCase())}</span>`;
  }
  $('metrics').innerHTML = [
    ['Ligas na base', data.leagues.length, 'Europa, Américas e Ásia'],
    ['Clubes na base', number.format(teams.length), 'Elencos de fonte única'],
    ['Jogadores na base', number.format(data.players.length), 'Elencos da temporada'],
    ['Valores confirmados', number.format(data.valuation_coverage.confirmed), `${data.valuation_coverage.unavailable} pendentes · sem preço inventado`],
  ].map(([label,value,note])=>`<div class="metric"><div class="metric-label">${label}</div><strong>${value}</strong><small>${note}</small></div>`).join('');
  $('hero-description').textContent = `${data.leagues.length} ligas, ${number.format(teams.length)} clubes e ${number.format(data.players.length)} jogadores. Explore os elencos e compare valores em euros na mesma escala global de overall.`;
  const snapshot = new Date(data.fetched_at_utc).toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo'});
  $('snapshot-date').textContent = `Valores consultados em ${new Date(data.valuation_checked_at_utc).toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo'})}`;
  $('team-filter').innerHTML += [...teams].sort((a,b)=>a.name.localeCompare(b.name,'pt-BR')).map(t=>`<option value="${esc(t.id)}">${esc(t.name)}</option>`).join('');

  function render() {
    const isPlayers = state.view === 'jogadores';
    const selectedLeague=leagueMap.get(state.league);
    $('league-filter').innerHTML='<option value="">Todas as ligas</option>'+data.leagues.filter(l=>(!state.region||l.region===state.region)&&(!state.country||l.country===state.country)).map(l=>`<option value="${esc(l.id)}">${esc(l.country)} · ${esc(l.name)} (${esc(l.season)})</option>`).join('');
    $('country-filter').innerHTML='<option value="">Escolha o país</option>'+[...new Set(data.leagues.filter(l=>l.region===state.region).map(l=>l.country))].map(v=>`<option${v===state.country?' selected':''}>${esc(v)}</option>`).join('');$('country-filter').disabled=!state.region;$('league-filter').disabled=!state.country;
    $('league-filter').value=state.league; $('region-filter').value=state.region;
    $('team-filter').innerHTML='<option value="">Todos os clubes</option>'+teams.filter(leagueMatches).sort((a,b)=>a.name.localeCompare(b.name,'pt-BR')).map(t=>`<option value="${esc(t.id)}">${esc(t.name)}</option>`).join('');
    document.querySelectorAll('[data-view]').forEach(b=>{
      b.classList.toggle('active', b.dataset.view === state.view);
      b.setAttribute('aria-pressed', String(b.dataset.view === state.view));
    });
    $('team-filter-wrap').hidden = !isPlayers;
    $('position-filter-wrap').hidden = !isPlayers;
    $('team-filter').value = state.team;
    $('position-filter').value = state.position;
    $('search').value = state.query;
    $('search').placeholder = isPlayers ? 'Buscar jogador, clube ou nacionalidade...' : 'Buscar clube...';
    const choices = isPlayers ? [['overall','Maior overall'],['potential','Maior potencial'],['value','Maior valor'],['age','Mais jovens'],['name','Nome A–Z']] : [['overall','Maior OVR dos 11'],['value','Maior valor de elenco'],['name','Nome A–Z']];
    $('sort').innerHTML = choices.map(([value,label])=>`<option value="${value}"${state.sort===value?' selected':''}>${label}</option>`).join('');
    $('section-kicker').textContent = isPlayers ? 'OBSERVAÇÃO DE JOGADORES' : 'EXPLORE O FUTEBOL MUNDIAL';
    $('explorer-heading').textContent = isPlayers ? (teamMap.get(state.team)?.name || selectedLeague?.name || 'Todos os jogadores') : (selectedLeague?.name || 'Clubes pelo mundo');
    $('clear-filters').hidden = !state.query && !state.team && !state.position && !state.league && !state.region && !state.country && state.sort==='overall';
    let records;
    const query = normalize(state.query.trim());
    if (isPlayers) {
      records = data.players.filter(p=>p.source_team_ids.some(id=>teamMap.has(id)&&leagueMatches(teamMap.get(id))) && (!state.team || p.source_team_ids.includes(state.team)) && (!state.position || p.position===state.position) && (!query || normalize(`${p.name} ${teamMap.get(p.team_id)?.name||''} ${p.nationality||''}`).includes(query)));
    } else records = teams.filter(t=>leagueMatches(t) && normalize(`${t.name} ${leagueMap.get(t.league_id)?.country||''}`).includes(query));
    records.sort((a,b)=>{
      let result;
      if (state.sort==='name') result = a.name.localeCompare(b.name,'pt-BR');
      else if(state.sort==='value') result = ((isPlayers?b.initial_value_eur:b.value)??-1) - ((isPlayers?a.initial_value_eur:a.value)??-1);
      else if(state.sort==='potential') result = (b.potential??-1)-(a.potential??-1);
      else if(state.sort==='age') result = (a.age_at_import??999)-(b.age_at_import??999);
      else result = (b.overall??-1)-(a.overall??-1);
      return result || a.name.localeCompare(b.name,'pt-BR');
    });
    $('club-detail').hidden = !isPlayers || !state.team;
    if (isPlayers && state.team) {
      const t = teamMap.get(state.team);
      $('club-detail').innerHTML = `<div class="club-detail">${monogram(t)}<div><h3>${esc(t.name)}</h3><p>${esc(leagueMap.get(t.league_id)?.name)} · ${t.squad.length} jogadores · ${t.ratedCount} valores confirmados · Idade média ${t.age?.toFixed(1).replace('.',',')||'—'} anos</p></div><div class="detail-stat"><strong>${money(t.value)}</strong><small>Elenco completo no Transfermarkt</small><br><a class="text-button" href="${esc(t.market_value_source_url)}" target="_blank" rel="noopener noreferrer">Consultar fonte</a></div></div>`;
    }
    const pages = Math.max(1,Math.ceil(records.length/pageSize));
    state.page = Math.min(state.page,pages);
    const start = (state.page-1)*pageSize;
    $('result-count').textContent = `${number.format(records.length)} ${isPlayers?'jogadores encontrados':'clubes encontrados'}${records.length ? ` · Exibindo ${start+1}–${Math.min(start+pageSize,records.length)}`:''}`;
    if (!records.length) $('results').innerHTML = '<div class="empty"><h3>Nenhum resultado por aqui.</h3><p>Tente outro nome ou remova os filtros para explorar a base.</p><button class="primary" data-reset>Limpar filtros</button></div>';
    else if (!isPlayers) $('results').innerHTML = `<div class="club-grid">${records.slice(start,start+pageSize).map(t=>`<button class="club-card" data-team="${esc(t.id)}" style="--club-color:${colors[t.id.split(':')[1]]||'#cef783'}" aria-label="Ver elenco de ${esc(t.name)}, OVR dos 11: ${Math.round(t.overall)}"><div class="club-card-top">${monogram(t)}<span class="club-name">${esc(t.name)}<span class="club-subtitle">${esc(leagueMap.get(t.league_id)?.name)} · ${esc(leagueMap.get(t.league_id)?.country)}</span></span>${badge(t.overall,'Overall médio dos 11 melhores')}</div><div class="club-stats"><div><span>Elenco no Transfermarkt</span><strong>${money(t.value)}</strong></div><div><span>Idade média</span><strong>${t.age?.toFixed(1).replace('.',',')||'—'} <span style="display:inline">anos</span></strong></div></div><div class="club-bottom"><span>${t.ratedCount}/${t.squad.length} valores · OVR ${t.overall==null?'—':Math.round(t.overall)}</span><span>Explorar elenco</span></div></button>`).join('')}</div>`;
    else $('results').innerHTML = `<div class="table-wrap" tabindex="0" role="region" aria-label="Tabela de jogadores, deslize para ver todas as colunas"><table><caption class="sr-only">Jogadores filtrados. Selecione um nome para abrir a ficha.</caption><thead><tr><th scope="col">JOGADOR / CLUBE</th><th scope="col">POS.</th><th scope="col">IDADE</th><th scope="col">OVR</th><th scope="col">POT.</th><th scope="col">VALOR DE MERCADO</th><th scope="col">FONTE</th></tr></thead><tbody>${records.slice(start,start+pageSize).map(p=>`<tr><td>${photo(p)}<button class="player-name" data-player="${esc(p.id)}">${esc(p.name)}</button><span class="player-club">${esc(teamMap.get(p.team_id)?.name||'Clube a revisar')}</span></td><td><span class="position ${esc(p.position)}">${position[p.position]||esc(p.position)}</span></td><td>${p.age_at_import??'—'}</td><td>${badge(p.overall)}</td><td><span class="potential">${p.potential??"—"}</span></td><td class="money" title="${p.initial_value_eur==null?"Valor não confirmado":esc(fullMoney.format(p.initial_value_eur))}">${money(p.initial_value_eur)}</td><td><span class="confidence ${p.initial_value_eur==null?'low':''}">${p.initial_value_eur==null?'Pendente':`<a href="${esc(p.market_value_url)}" target="_blank" rel="noopener noreferrer">Transfermarkt</a>`}</span></td></tr>`).join('')}</tbody></table></div>`;
    $('pagination').innerHTML = pages>1 ? `<button data-page="${state.page-1}"${state.page===1?' disabled':''}>Anterior</button><span>Página ${state.page} de ${pages}</span><button data-page="${state.page+1}"${state.page===pages?' disabled':''}>Próxima</button>` : '';
  }
  function setView(view,team='') {
    Object.assign(state,{view,team,query:'',position:'',sort:'overall',page:1});
    if(team){state.league=teamMap.get(team)?.league_id||'';state.region=leagueMap.get(state.league)?.region||'';state.country=leagueMap.get(state.league)?.country||'';}
    history.replaceState(null,'',`#${view}${team?'/'+encodeURIComponent(team):''}`);
    render();
  }
  function reset(){Object.assign(state,{query:'',team:'',position:'',sort:'overall',page:1,league:'',region:''});history.replaceState(null,'',`#${state.view}`);render();}
  function playerDialog(id) {
    const p = playerMap.get(id); if(!p) return;
    const team = teamMap.get(p.team_id);
    const attrNames = {ritmo:'Ritmo',finalizacao:'Finalização',passe:'Passe',drible:'Drible',defesa:'Defesa',fisico:'Físico',reflexos:'Reflexos',posicionamento:'Posicionamento',manejo:'Manejo',reposicao:'Reposição'};
    const stats = [['Jogos',p.stats.appearances??0],['Gols',p.stats.totalGoals??0],['Assistências',p.stats.goalAssists??0]];
    if(p.position==='G'){stats[1]=['Defesas',p.stats.saves??0];stats[2]=['Gols sofridos',p.stats.goalsConceded??0];}
    $('player-content').innerHTML = `<p class="eyebrow">FICHA DO JOGADOR · BASE MUNDIAL</p><div class="player-header">${photo(p)}${badge(p.overall)}<div><h2 id="player-title">${esc(p.name)}</h2><p>${esc(team?.name||'Clube a revisar')} · ${positionLabel[p.position]||esc(p.position)}</p></div></div><div class="player-summary"><div><span>Idade na base</span><strong>${p.age_at_import??'—'} anos</strong></div><div><span>Potencial estimado</span><strong>${p.potential==null?"Pendente":p.potential+" OVR"}</strong></div><div><span>Valor Transfermarkt</span><strong>${money(p.initial_value_eur)}</strong></div></div><p>${esc(p.nationality||'Nacionalidade não informada')} · ${p.initial_value_eur==null?"Valor de mercado não confirmado":esc(fullMoney.format(p.initial_value_eur))}</p><h3>${esc(p.rating_source_label)} · atributos</h3>${p.overall==null?'<p>OVR, potencial e atributos pendentes até confirmar o valor de mercado deste jogador.</p>':''}${Object.entries(p.attributes).map(([key,value])=>`<div class="attribute"><span>${attrNames[key]||esc(key)}</span><div class="bar" aria-hidden="true"><i style="width:${Number(value)}%"></i></div><strong>${value}</strong></div>`).join('')}<h3>Identificação na fonte</h3><p>${esc(p.position_name)} · ${esc(leagueMap.get(team?.league_id)?.name||'Vínculo de clube a revisar')}<br>${p.roster_conflict?'Jogador listado em mais de um clube: revisar vínculo antes de iniciar um save.':'Elenco de '+esc(leagueMap.get(team?.league_id)?.season||'temporada consultada')}</p><p class="player-footnote">${p.initial_value_eur==null?'Sem correspondência e valor confirmados no Transfermarkt. O preço e a nota antigos foram removidos.':`Valor de mercado consultado no Transfermarkt em ${new Date(p.market_value_fetched_at_utc).toLocaleDateString('pt-BR',{timeZone:'America/Sao_Paulo'})}.<br><a href="${esc(p.market_value_url)}" target="_blank" rel="noopener noreferrer">Conferir valor no Transfermarkt</a><br>OVR e atributos usam a mesma escala global de mercado, idade e posição; são estimativas próprias, não notas do FUTBIN ou oficiais da EA/Konami.`}<br><a href="${esc(p.transfermarkt_url)}" target="_blank" rel="noopener noreferrer">Ver perfil no Transfermarkt</a></p>`;
    $('player-dialog').showModal();
  }
  document.addEventListener('click',e=>{
    const view=e.target.closest('[data-view]');if(view)setView(view.dataset.view);
    const team=e.target.closest('[data-team]');if(team){setView('jogadores',team.dataset.team);$('explorer-heading').scrollIntoView({behavior:'auto',block:'start'});}
    const player=e.target.closest('[data-player]');if(player)playerDialog(player.dataset.player);
    const page=e.target.closest('[data-page]');if(page && !page.disabled){state.page=Number(page.dataset.page);render();$('explorer-heading').scrollIntoView({behavior:'auto',block:'start'});}
    const close=e.target.closest('[data-close]');if(close)$(close.dataset.close).close();
    if(e.target.closest('[data-reset]'))reset();
  });
  $('search').addEventListener('input',e=>{state.query=e.target.value;state.page=1;render();});
  $('team-filter').addEventListener('change',e=>{state.team=e.target.value;state.page=1;history.replaceState(null,'',`#jogadores${state.team?'/'+encodeURIComponent(state.team):''}`);render();});
  $('position-filter').addEventListener('change',e=>{state.position=e.target.value;state.page=1;render();});
  $('league-filter').addEventListener('change',e=>{state.league=e.target.value;state.team='';state.page=1;render();});
  $('country-filter').addEventListener('change',e=>{state.country=e.target.value;state.league='';state.team='';state.page=1;render();});
  $('region-filter').addEventListener('change',e=>{state.region=e.target.value;state.country='';state.league='';state.team='';state.page=1;render();});
  $('sort').addEventListener('change',e=>{state.sort=e.target.value;state.page=1;render();});
  $('clear-filters').addEventListener('click',reset);
  ['about-button','method-button'].forEach(id=>$(id).addEventListener('click',()=>$('about-dialog').showModal()));
  document.querySelectorAll('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target===d){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();}}));
  $('download').addEventListener('click',()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='linha-de-fundo-base-mundial-2026.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  function fromHash(){
    const [view,team] = location.hash.slice(1).split('/');
    if(['clubes','jogadores'].includes(view))state.view=view;
    try{const id=decodeURIComponent(team||'');state.team=state.view==='jogadores'&&teamMap.has(id)?id:'';}catch{state.team='';}
    if(state.team){state.league=teamMap.get(state.team).league_id;state.region=leagueMap.get(state.league)?.region||'';state.country=leagueMap.get(state.league)?.country||'';}
    render();
  }
  window.addEventListener('hashchange',fromHash);
  fromHash();
})();
