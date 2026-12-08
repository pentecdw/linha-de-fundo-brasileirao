# Linha de Fundo — Brasileirão Scout

Explorador estático dos elencos da Série A de 2026. Consulta de clubes, jogadores, overalls próprios, potencial e valores iniciais em euros.

## Abrir

Abra `index.html` diretamente no navegador ou sirva a pasta com:

```sh
python -m http.server 8000
```

Acesse `http://localhost:8000`. Não requer dependências, build, chave de API ou backend. Fontes do Google são opcionais; há fontes locais de fallback.

## Recursos

- 20 clubes e 946 jogadores da base inicial.
- Busca sem distinção de acentos, filtros por clube e posição.
- Ordenação por overall, potencial, preço, idade ou nome.
- Ficha com atributos estimados e estatísticas da fonte.
- Paginação, layout responsivo e navegação por teclado.
- Download da base JSON e links diretos de clubes via fragmento de URL.

## Dados e limites

Snapshot obtido em 08/12/2026 da API pública da ESPN, competição `bra.1`, temporada 2026. Os elencos refletem a resposta do provedor e podem incluir atletas que já saíram durante a temporada. Não constituem uma auditoria de registros da CBF.

Os atributos, potenciais e preços são heurísticas de protótipo, não avaliações de EA FC, PES, eFootball ou Transfermarkt. Atributos de perfil por posição não medem diretamente habilidades observadas. Atletas com menos jogos podem ser subestimados. O OVR dos 11 considera os 11 maiores overalls sem montar uma formação válida. Os valores em euros são preços de jogo, sem conversão cambial.

Consulte a tela “Ver critérios” e `METODOLOGIA.txt` para detalhes. Acesso público à fonte não comprova licença de uso comercial; os dados e marcas de terceiros mantêm seus direitos. Não se atribui uma licença aberta aos dados da ESPN.

Simulação de partidas, contratos, transferências e saves não estão implementados nesta versão.

## Atualização manual

Execute `python scripts/importar_brasileirao.py`. O importador grava arquivos JSON ao lado do script; revise os resultados e execute `python scripts/preparar_dados.py` para substituir `assets/data.js`. A atualização não é automática. Conferir temporada e composição da liga antes de usar em outro ano.

## Publicação

Projeto compatível com GitHub Pages: publicar a branch `main`, pasta `/` em Settings → Pages. Todos os caminhos são relativos, compatíveis com subdiretórios de projetos.

## Verificação

```sh
node --check assets/app.js
python scripts/verificar.py
```

O segundo comando valida integridade da base, vínculos de clubes, faixas de notas e arquivos locais referenciados no HTML.
