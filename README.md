# Projeto Final · Grupo 09 — Economia: Dólar, Selic e inflação

Disciplina de Data Science · Engenharia de Software · UniEVANGÉLICA · 8o período

## Tema e pergunta-guia

**Tema:** câmbio, juros e inflação no Brasil. O ponto de partida é o dataset do trabalho de limpeza: dólar PTAX e meta Selic da API SGS do Banco Central.

**Pergunta-guia:** Como a Selic reagiu à inflação nos últimos 10 anos, e o dólar acompanhou?

**Período:** janeiro de 2016 a dezembro de 2025.

## Integrantes

- Luiz Henrique Cunha Siqueira (matrícula 2311269)
- Marcos Paulo Moreira Damascena (matrícula 2310004)
- Pedro Henrique Matias Echebarria (matrícula 2310055)
- João Paulo Arantes (matrícula 2310138)

## Fontes de dados

| # | Fonte | Publicador | Link | Data da coleta | Formato |
|---|---|---|---|---|---|
| Principal | SGS série 1: taxa de câmbio, dólar PTAX (venda), diária | Banco Central do Brasil | https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01/01/2016&dataFinal=31/12/2020 (e a janela 2021–2025) | 06/12/2026 | JSON (API) |
| Principal | SGS série 432: meta da taxa Selic definida pelo Copom (% a.a.), diária | Banco Central do Brasil | https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados?formato=json&dataInicial=01/01/2016&dataFinal=31/12/2020 (e a janela 2021–2025) | 06/12/2026 | JSON (API) |
| Nova 1 | SIDRA tabela 1737: IPCA, variação mensal (v63) e acumulada em 12 meses (v2265) | **IBGE** | https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/63,2265/p/201501-202612 · tabela: https://sidra.ibge.gov.br/tabela/1737 | 06/12/2026 | JSON (API) |
| Nova 2 | Boletim Focus: expectativa de mercado para o IPCA dos próximos 12 meses (mediana, série suavizada) | Banco Central do Brasil (API Olinda) | https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoInflacao12Meses | 06/12/2026 | JSON (API OData) |

A URL exata de cada requisição e a data em que ela foi feita ficam registradas em `dados/brutos/coleta.json`, que o notebook gera na coleta.

**Sobre as fontes:** o enunciado sugere o IPCA pela série 433 do SGS e as expectativas do Focus. As duas são publicadas pelo Banco Central, o mesmo publicador da fonte principal. Por isso o grupo busca o IPCA direto no IBGE, que calcula o índice, pela API SIDRA. É o mesmo dado da série 433, vindo do publicador original.

## Estrutura

```
projeto-grupo09/
├── README.md
├── requirements.txt
├── dados/
│   ├── brutos/        # respostas das APIs sem alteração + coleta.json
│   ├── tratados/      # base diária e base mensal integrada (CSV)
│   └── projeto.db     # banco SQLite gerado pelo notebook 02
├── notebooks/
│   ├── 01_extracao_integracao.ipynb
│   ├── 02_etl_sql.ipynb            # carga no SQLite, consultas e VIEW
│   └── 03_eda_visualizacao.ipynb   # perguntas, hipóteses e gráficos
├── sql/consultas.sql               # consultas do notebook 02
├── figuras/                        # 7 gráficos e o painel final do notebook 03 (PNG)
└── docs/
    ├── dicionario_dados.md         # tabelas, colunas, unidades e fontes
    ├── diagrama_pipeline.md        # fluxo em Mermaid (+ diagrama_pipeline.png)
    ├── resumo_executivo.pdf        # 1 página para o público
    ├── pitch_slides.pdf            # slides do vídeo
    ├── roteiro_pitch.md            # sugestão de fala, dividida entre os 4
    └── gerar_documentos.py         # gera o PNG do diagrama e os dois PDFs
```

## Como rodar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```

Rode os notebooks na ordem: `01_extracao_integracao`, `02_etl_sql` e `03_eda_visualizacao`. O 02 gera `dados/projeto.db` e `sql/consultas.sql`; o 03 gera as figuras em `figuras/`.

Depois, para refazer o diagrama, o resumo executivo e os slides:

```bash
python docs/gerar_documentos.py
```

No Jupyter: **Kernel → Restart & Run All**. Na primeira execução, o notebook baixa as quatro fontes e salva as respostas em `dados/brutos/`. Nas execuções seguintes, ele usa esses arquivos e funciona sem internet. Para coletar de novo, mude `REBAIXAR = True` na primeira célula.

## Status

- [x] **CP1:** fontes escolhidas, extração, limpeza, harmonização da chave e merges validados com `indicator=True` e `validate=`
- [x] **CP2:** `DataFrame.join` no notebook 01, banco SQLite com 4 tabelas tipadas, 10 consultas comentadas, VIEW `vw_painel_mensal` e conferência com Pandas
- [x] **CP3:** notebook 02 concluído (10 consultas, VIEW e conferência com Pandas) e notebook 03 parcial: público-alvo, Big Idea, 5 perguntas com hipóteses e status provisório, análises univariada e bivariada e 5 gráficos em `figuras/`
- [x] **Entrega final (material):** notebook 03 completo, com status final das hipóteses, 7 gráficos de 5 tipos, exercício antes/depois e painel final; dicionário de dados, diagrama do pipeline, resumo executivo, slides e roteiro do pitch em `docs/`
- [ ] Commits de todos os integrantes
- [ ] Vídeo do pitch (5 a 7 minutos, todos falando)

**Link do vídeo:** (a preencher pelo grupo)
