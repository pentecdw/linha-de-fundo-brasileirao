# Linha de Fundo — Brasileirão Scout

Explorador dos elencos da Série A de 2026, com valores de mercado do Transfermarkt em euros e overalls próprios derivados desses valores.

**[Abrir o site](https://pentecdw.github.io/linha-de-fundo-brasileirao/)**

## Uso

Abra `index.html` no navegador ou execute `python -m http.server 8000` e acesse `http://localhost:8000`. Site estático sem dependências de execução, backend, build ou chaves de API. As fontes do Google são opcionais, com fallback local.

Busca sem acentos, filtros por clube e posição, ordenação, fichas de jogadores, paginação e download JSON. Layout responsivo e controles por teclado.

## Correção da base de valores — 08/12/2026

O modelo inicial de preços por overall foi removido. Agora os valores vêm das tabelas públicas de elencos detalhados do Transfermarkt, preservadas em `assets/market-values.json`, com links e horários de consulta.

- 20 clubes, 946 jogadores na lista original da ESPN.
- 600 jogadores com correspondência e valor confirmados.
- 346 sem valor confirmado: preço, overall, potencial e atributos ficam pendentes, sem usar estimativas antigas.
- Valores publicados dos elencos: Flamengo €211,25 milhões; Coritiba €50,3 milhões.

O total exibido para cada clube é o total do seu elenco completo publicado no Transfermarkt, e não a soma parcial dos jogadores associados à lista ESPN. Os elencos das duas fontes podem ter tamanhos diferentes. A cobertura aparece em cada clube. O Transfermarkt arredonda alguns totais de clubes; os valores individuais são preservados sem novo arredondamento.

O cruzamento usa nome, clube e nascimento. Nomes divergentes precisam de confirmação pelo nascimento; fora do clube, exigimos nome e nascimento exatos. Divergências ou ambiguidades ficam pendentes. Cada valor confirmado permite abrir sua página de origem.

A data da consulta é diferente da data da avaliação do Transfermarkt. O snapshot não se atualiza automaticamente. Não são preços garantidos de transferência ou salários.

## Overall de mercado v2

`OVR = arredondar(65 + 15 × log10(valor_eur / 1.000.000) + ajuste_etario)`

Limites: 45–90. O ajuste soma 0,6 por ano acima de 28 (30 para goleiros), até +6, e desconta 0,4 por ano abaixo de 23, até −3. Assim €1 milhão parte de 65 e €10 milhões, de 80, antes do ajuste. Para idade desconhecida, o ajuste é zero.

Esse modelo aproxima capacidade pelo mercado; preço também reflete contrato, potencial e outros fatores. Não é uma avaliação técnica nem reproduz EA FC/PES/eFootball. Atributos usam perfis por posição centrados no OVR recalculado; ritmo também usa idade. Potencial adiciona 1,1 ponto por ano abaixo de 27, até +10 e teto 94. O OVR dos 11 considera os 11 maiores overalls confirmados sem montar uma formação válida.

## Reaplicar e verificar

`python scripts/reavaliar.py` reaplica o snapshot de preços ao elenco atual do site e grava um relatório local de correspondências, ignorado pelo Git. Não acessa a rede nem inventa preços ausentes.

Para renovar somente o elenco ESPN, execute `python scripts/importar_brasileirao.py`, revise seus JSONs e rode `python scripts/preparar_dados.py`; o segundo comando também reaplica os valores e OVRs v2 do snapshot Transfermarkt existente. Atualizar o elenco não renova os valores de mercado; para isso é necessário consultar novamente a fonte e revisar `assets/market-values.json` antes de recalibrar. Não execute o importador v1 isoladamente como base final de preços.

```sh
node --check assets/app.js
python scripts/verificar.py
```

As verificações validam identidades, ausência de duplicatas, valores exatamente iguais ao snapshot, campos pendentes, faixas do novo modelo, referências locais e a regressão na comparação Flamengo/Coritiba.

## Publicação e escopo

GitHub Pages: branch `main`, pasta `/`. Caminhos relativos compatíveis com subdiretórios de projetos. Simulação, escalações, transferências e saves ainda não estão implementados.

Dados e marcas pertencem aos respectivos titulares. O acesso público às fontes não comprova uma licença de redistribuição comercial; este repositório não atribui licença aberta aos dados de ESPN ou Transfermarkt.
