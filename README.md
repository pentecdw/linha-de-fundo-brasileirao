# Linha de Fundo — World Scout e Modo Carreira

**[Abrir o modo carreira](https://pentecdw.github.io/linha-de-fundo-brasileirao/carreira.html)** · [Explorar a base mundial](https://pentecdw.github.io/linha-de-fundo-brasileirao/?v=4)

Base mundial para preparar um modo carreira: 22 ligas, 414 clubes e 12.029 jogadores únicos, consultados em 08/12/2026. Valores em euros do Transfermarkt; overalls e atributos próprios em uma escala comum entre todos os países.

## Cobertura

11.470 jogadores com valor de mercado e OVR estimado; 559 sem valor e nota confirmados. Não há jogadores duplicados entre elencos nesta importação. Cada jogador tem um ID estável do Transfermarkt; a estrutura preserva todos os vínculos se uma coleta futura trouxer conflitos.

| País | Liga | Edição consultada |
|---|---|---|
| Inglaterra | Premier League | 26/27 |
| Espanha | LaLiga | 26/27 |
| Itália | Serie A | 26/27 |
| Alemanha | Bundesliga | 26/27 |
| França | Ligue 1 | 26/27 |
| Portugal | Liga Portugal | 26/27 |
| Holanda | Eredivisie | 26/27 |
| Turquia | Süper Lig | 26/27 |
| Estados Unidos / Canadá | MLS | 2026 |
| México | Liga MX | 26/27 |
| Arábia Saudita | Saudi Pro League | 26/27 |
| Brasil | Brasileirão Série A | 2026 |
| Brasil | Brasileirão Série B | 2026 |
| Argentina | Liga Profesional | 2026 |
| Bolívia | División Profesional | 2026 |
| Chile | Liga de Primera | 2026 |
| Colômbia | Liga DIMAYOR | 2026 |
| Equador | LigaPro | 2026 |
| Paraguai | Primera División | 2026 |
| Peru | Liga 1 | 2026 |
| Uruguai | Liga AUF | 2026 |
| Venezuela | Liga FUTVE | 2026 |

“Todas as ligas da América do Sul” corresponde aqui à primeira divisão dos dez países da CONMEBOL, além da Série B brasileira solicitada. Nos países com Apertura/Clausura, usamos uma edição por país; os nomes completos e as URLs originais estão no snapshot. Não multiplicamos os clubes por fases do mesmo campeonato.

A base mundial substitui os antigos elencos ESPN pelos elencos consultados no Transfermarkt, inclusive no Brasil. Isso remove a divergência entre listas das duas fontes. Alguns totais publicados são arredondados pela fonte e podem diferir ligeiramente da soma individual. Data de consulta não significa data de avaliação de mercado.

## Explorar

Filtros por região, liga/temporada, clube e posição. Busca sem acentos por jogador, clube ou nacionalidade; ordenação por OVR, potencial, valor, idade e nome; paginação de clubes e atletas; fichas individuais com fonte; download da base JSON. Layout responsivo e navegação por teclado.

Abra `index.html` no navegador ou execute `python -m http.server 8000`. Não requer backend, build ou dependências de execução. Fontes do Google são opcionais, com fallback local. O nome histórico do repositório e a URL foram mantidos para preservar o acesso existente.

## Overalls e FUTBIN

**Nenhuma nota desta importação foi extraída do FUTBIN.** A página pública pôde ser consultada, mas a tentativa de coleta automática recebeu HTTP 403. Não atribuímos estimativas próprias a essa fonte nem contornamos o bloqueio.

A estrutura aceita referências verificadas de cartas comuns em `assets/ratings-overrides.json`, com ID do jogador, OVR, atributos, fonte, URL e tipo `base`. O arquivo está vazio nesta versão. Cartas especiais, evoluções, ídolos e preços em moedas de Ultimate Team não integram a base de valores em euros.

Modelo global v3: `OVR = round(67 + 12*log10(valor_eur/1.000.000) + ajuste_etario)`, limitado a 40–95. €1 milhão parte de 67; €10 milhões, 79; €100 milhões, 91. A curva logarítmica evita comprimir todos os grandes jogadores no mesmo teto e é igual para todas as ligas.

O ajuste soma 0,6 ponto por ano acima de 28 (30 para goleiros), até +8, e desconta 0,4 por ano abaixo de 23, até −3. Idade é calculada pelo nascimento na data do snapshot; se desconhecida, ajuste zero. O potencial acrescenta 1,1 por ano abaixo de 27, até +10 e teto 97. Atributos usam perfis por posição centrados no OVR, com ajuste etário no ritmo.

Este é um indicador de jogo baseado no mercado, não uma medição técnica de capacidade, uma calibração validada por partidas ou uma nota oficial EA/Konami/FUTBIN. Contrato, idade e potencial afetam preços. O OVR dos 11 considera os 11 maiores overalls confirmados, sem validar formação. A ausência de valor não vira preço zero nem nota inventada.

## Atualizar e verificar

O snapshot público completo fica em `assets/market-values.json`, com fonte e horário por clube e liga. `scripts/construir_base.py` transforma esse arquivo em `assets/data.js`, sem rede e sem modificar os valores de mercado. `scripts/reavaliar.py` e `scripts/preparar_dados.py` são atalhos para o construtor mundial. O importador ESPN antigo é legado e não alimenta a base mundial.

Para uma nova coleta manual:

```sh
python -m pip install -r scripts/requirements.txt
python scripts/coletar_mundo.py
```

A saída e o cache ficam em `work/mundo/`, ignorados pelo Git. O importador usa duas consultas simultâneas no máximo, intervalos e tentativas limitadas. Revise as temporadas, erros, quantidades de clubes e jogadores antes de copiar `work/mundo/snapshot.json` para `assets/market-values.json` e reconstruir. Remova ou renomeie o cache local quando desejar uma coleta nova: arquivos existentes são reutilizados, não renovados automaticamente.

```sh
python scripts/construir_base.py
python scripts/verificar.py
node --check assets/app.js
```

As verificações cobrem todas as ligas solicitadas, identidades únicas, vínculos, quantidade dos elencos, equivalência de valores com a fonte, campos pendentes, limites de atributos e referências HTML. O construtor sinaliza vínculos simultâneos e divergências de valor para revisão.

## Escopo e publicação

GitHub Pages: branch `main`, pasta `/`. Caminhos relativos compatíveis com o projeto. Ao trocar scripts de dados, alterar o parâmetro de versão no HTML evita carregar dados antigos do cache.

O modo carreira é uma central do administrador, pensada para decisões combinadas por WhatsApp. Não há contas individuais, servidor de jogo ou sincronização entre dispositivos. O GitHub Pages publica o aplicativo e a base, não os saves privados.

## Modo carreira implementado

- Múltiplos saves independentes em IndexedDB, com cópia própria dos jogadores e clubes, exportação e importação de backups JSON. Importação cria outro save e não sobrescreve o anterior. Cada gravação de save e metadados é uma transação; revisões impedem sobrescritas silenciosas entre abas.
- O administrador informa a verba no início de cada temporada: definir novo saldo ou adicionar ao existente. A verba é igual para os clubes com manager e não é concedida à CPU; saldos podem ser editados individualmente e essas decisões são auditadas. Nenhum orçamento de produção é imposto pelo código.
- Managers identificados pelo nome, clubes e jogadores editáveis; criação de clubes e atletas personalizados e edição de atributos, OVRs, potencial e valores dentro do save.
- Escalações com 11 titulares, banco de até 7, seis formações, estilo, mentalidade e pressão; campo visual com retratos. Se uma transferência invalidar os titulares, o motor recompõe os 11. Reservas ficam registrados, mas ainda não ocorrem substituições durante o jogo.
- Propostas e transferências com saldo validado, preço da base sugerido e preço final editável. Histórico guarda referência, valor pago, comprador, vendedor, temporada e observação do acordo. Alocação administrativa não movimenta dinheiro e é registrada separadamente.
- Duas propostas ativas de clubes diferentes pelo mesmo atleta abrem leilão. O administrador escolhe o vencedor entre interessados e o preço efetivo; uma transferência direta não pode contornar o leilão aberto.
- Ligas de 2–40 clubes, turno único ou ida e volta; copas de 2–128, com folgas e pênaltis em empates. Participantes de cada competição são escolhidos manualmente, inclusive misturando ligas. Um clube pode disputar mais de uma competição. Participantes só podem mudar antes da primeira partida.
- Simulação por partida, rodada ou competição inteira. Resultados não podem ser simulados novamente. Classificação e premiação são calculadas e o prêmio é creditado uma vez. Correção administrativa de placar preserva eventos antigos na auditoria e recalcula tabela/prêmio, respeitando fases posteriores já disputadas nas copas.
- Relatórios de todas as partidas preservam placar, eventos de gol, escalações e banco utilizados, formações, táticas, força, posse, finalizações, estimativa de gols, semente e horário. Transferências e edições futuras não mudam esses retratos. A aba Partidas salvas reúne o ano atual e as temporadas arquivadas.
- Avanço de temporadas arquiva competições e seus relatórios, preserva transferências, encerra propostas e leilões abertos, avança idades e recria competições concluídas. Competições ativas precisam ser concluídas ou arquivadas antes. OVRs não evoluem automaticamente ainda.
- 405 escudos e 11.005 retratos associados às URLs públicas observadas na fonte, carregados sob demanda; alternativas por iniciais quando ausentes ou indisponíveis. Imagens não foram baixadas nem armazenadas no repositório.

### Motor de partidas v1

A força é a média dos 11 titulares, com penalidade de 8 por setor inadequado ou 18 para goleiro fora de posição. Jogadores sem nota usam OVR 50 por padrão, editável nas regras. Mando padrão +3; o administrador pode configurar de 0 a 10. Estilo, mentalidade e pressão aplicam ajustes pequenos de ataque/exposição e confrontos táticos. Gols usam sorteios Poisson, com médias esperadas limitadas a 0,2–4,5 por clube e semente persistida por partida. Gols esperados e estatísticas são saídas do modelo, não dados de partidas reais. Goleadores vêm dos titulares, ponderados por posição e OVR.

Pontos corridos usam 3 por vitória, 1 por empate; desempate por pontos, saldo, gols e nome. Copas personalizadas são em jogo único; modelos brasileiros também têm eliminatórias de ida e volta, sem gol qualificado, e a disputa de pênaltis simplificada é registrada como 5–4. O administrador controla quando avançar cada competição: não há calendário global com datas, congestionamento ou descanso. Atributos detalhados ficam nas fichas; o motor v1 calcula força pelo OVR, setor e táticas.

### Persistência e limites

Saves pertencem ao navegador e à origem do site. Limpar os dados do navegador, usar outro computador ou mudar de domínio não transfere o progresso. Use Exportar backup e depois Importar backup no destino. O modo privado e políticas de armazenamento podem limitar a persistência. O aplicativo só confirma uma ação após a transação IndexedDB concluir; erro de gravação preserva o estado anterior. Não publique backups com nomes e decisões privadas no repositório público.

Esta é a primeira versão jogável para testes administrativos, não um simulador completo de gestão profissional. Ainda faltam contratos, salários, empréstimos, janelas de mercado, lesões, suspensões, substituições, evolução automática, categorias de base, cartões/objetivos financeiros, calendário global e acesso compartilhado com permissões por manager. Essas regras podem ser definidas com os amigos e incorporadas depois.

### Testes do modo carreira

```sh
node --test scripts/career.test.cjs scripts/brasil.test.cjs
node --check assets/career-engine.js
node --check assets/career.js
```

32 testes cobrem orçamento obrigatório, dinheiro das transferências, invalidação de escalações após venda, propostas e leilões, confrontos, copas com quantidades pares/ímpares, persistência dos retratos, premiação única, temporada seguinte, clubes/atletas personalizados, correção de placares e validação de backups. O fluxo de criação do save, rodada com 10 partidas, relatório, leilão com preço final diferente da referência, escalação e recarga do navegador foi conferido pela interface.

Dados e marcas permanecem de seus respectivos titulares. O acesso público às fontes não comprova licença de redistribuição comercial; este repositório não atribui licença aberta aos dados de terceiros.


## Atualização de navegação e competições — 09/12/2026

Menu lateral recolhível e atalhos fixos no celular. Seleção em cascata por região, país e liga nos clubes, escalações, mercado e criação de competições. Valores visíveis e entradas monetárias usam euros em milhões: 100 = €100 milhões; 0,25 = €250 mil. O armazenamento continua em euros inteiros.

Saves novos com pacote Brasil incluem Séries A/B, 27 estaduais, Copa do Brasil, Libertadores, Sul-Americana e Intercontinental anual: 33 competições em 2026. Mundial de 32 clubes aparece somente no ciclo 2025/2029/2033. Os clubes suplementares elevam a base da carreira a 652 clubes e 17.527 jogadores; o explorador mundial mantém as 22 ligas originais. Saves antigos preservam seu snapshot; para o pacote completo é necessário criar outro universo.

A verba definida pelo administrador é liberada uma vez por temporada apenas aos clubes com manager. Ao cadastrar um manager, a opção de liberar a verba aparece na ficha. A simulação até a metade para na metade das rodadas previstas de cada competição; na Série A/B, rodada 19. Isso não representa uma data global do calendário. Relatórios ficam salvos.

Modelos reproduzem entradas/fases da Copa do Brasil 2026 (126 clubes), Libertadores e Sul-Americana, incluindo transferências de eliminados e terceiros da Libertadores. O Intercontinental usa o campeão da Libertadores do save. Paulista e Carioca reproduzem seus formatos principais de 2026, sem torneios secundários ou rebaixamento. Os outros 25 estaduais usam participantes de referência e formato explicitamente adaptado: turno único, quatro classificados, semifinais e final em ida e volta. Amazonense tem lista de referência 2027.

As classificações nacionais para edições futuras, acesso/rebaixamento, critérios detalhados de sorteio e mudanças anuais de regulamento ainda exigem revisão administrativa. A próxima temporada reutiliza as listas de referência; não é uma reprodução automática da classificação real nem da regra da Copa do Brasil de 2027. Campeões dos outros continentes no Intercontinental usam referência 2026. Mundial de 32 clubes reutiliza participantes de referência 2025.

Alguns clubes suplementares têm elenco parcial. Somente clubes da CPU podem preencher vagas de simulação com a força padrão de jogador sem nota (50, editável); o relatório mostra quantas vagas foram aproximadas. Nenhum atleta real é inventado. Clubes com manager precisam de 11 jogadores cadastrados.

Opções do save → Gerenciar / excluir saves move os selecionados para uma lixeira recuperável, com botão Restaurar. Não apaga automaticamente dados de outros dispositivos: saves pertencem ao navegador e à origem.

Fontes dos modelos:

- [CBF: Copa do Brasil 2026](https://stcbfsiteprdimgbrs.blob.core.windows.net/img-site/cdn/REC_Copa_do_Brasil_2026_66989a5426.pdf)
- [CONMEBOL: Libertadores 2026](https://cdn.conmebol.com/wp-content/uploads/2025/12/Manual-de-Clubes-CONMEBOL-Libertadores-2026-ESP.pdf)
- [CONMEBOL: Sul-Americana 2026](https://cdn.conmebol.com/wp-content/uploads/2025/12/Manual-de-Clubes-CONMEBOL-Sudamericana-2026-ESP.pdf)
- [FERJ: Carioca 2026](https://servicos.fferj.com.br/Noticias/View/23148)
- [FPF: Paulista 2026](https://futebolpaulista.com.br/Repositorio/Competicao/Regulamento/1551/1551_639002025107690404.pdf)
- [FIFA: Intercontinental 2026](https://inside.fifa.com/tournament-organisation/news/match-schedule-announced-ntercontinental-cup-qatar-2026)

Participantes, fontes e notas de cada modelo estão também no aplicativo e em assets/brasil-presets.js. Os nove testes adicionais verificam concessão de verba, rodada 19, 27 estados, entradas/fases da Copa do Brasil, Paulista, Carioca, ligação Libertadores/Sul-Americana, Intercontinental e Mundial de 32 clubes.
