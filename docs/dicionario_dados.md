# Dicionário de dados

Período coberto: janeiro de 2016 a dezembro de 2025 (o IPCA vai de 2015 a 2026 para a auditoria do merge). Coleta feita em 06/12/2026; as URLs exatas ficam em `dados/brutos/coleta.json`.

Convenções:

- Datas no formato `AAAA-MM-DD`. Nas tabelas mensais, o mês é o primeiro dia (`2024-06-01` = junho de 2024).
- Taxas em **% ao ano** e variações em **%**, sempre em pontos percentuais (14,25 = 14,25%).
- Dólar em **R$ por US$**.

## Fontes

| Código | Série | Publicador | Frequência |
|---|---|---|---|
| SGS 1 | Dólar PTAX, cotação de venda | Banco Central do Brasil | Dias úteis |
| SGS 432 | Meta da Selic definida pelo Copom | Banco Central do Brasil | Todos os dias do calendário |
| SIDRA 1737 | IPCA, variação no mês (v63) e acumulada em 12 meses (v2265) | IBGE | Mensal |
| Focus | Mediana da expectativa de IPCA para os próximos 12 meses, série suavizada, base de cálculo 0 | Banco Central do Brasil (API Olinda) | Dias úteis |

## Banco SQLite `dados/projeto.db`

### Tabela `cambio_diario` (2.510 linhas)

| Coluna | Tipo | Unidade | Origem | Descrição |
|---|---|---|---|---|
| `data` | TEXT, chave primária | data | SGS 1 | Dia útil da cotação |
| `dolar` | REAL | R$ por US$ | SGS 1 | Dólar PTAX de venda no dia |

### Tabela `selic_diaria` (3.653 linhas)

| Coluna | Tipo | Unidade | Origem | Descrição |
|---|---|---|---|---|
| `data` | TEXT, chave primária | data | SGS 432 | Dia do calendário, inclusive fins de semana e feriados |
| `selic_meta` | REAL | % a.a. | SGS 432 | Meta da Selic em vigor no dia |

### Tabela `ipca_mensal` (142 linhas, jan/2015 a out/2026)

| Coluna | Tipo | Unidade | Origem | Descrição |
|---|---|---|---|---|
| `mes` | TEXT, chave primária | mês | SIDRA 1737 | Mês de referência |
| `ipca_mensal` | REAL | % | SIDRA 1737, v63 | Variação do IPCA no mês |
| `ipca_12m` | REAL | % | SIDRA 1737, v2265 | IPCA acumulado nos últimos 12 meses |

### Tabela `expectativa_focus` (2.510 linhas)

| Coluna | Tipo | Unidade | Origem | Descrição |
|---|---|---|---|---|
| `data` | TEXT, chave primária | data | Focus | Dia da pesquisa |
| `expectativa_ipca_12m` | REAL | % | Focus, campo `Mediana` | Mediana da inflação que o mercado espera para os 12 meses seguintes |
| `respondentes` | INTEGER | instituições | Focus, campo `numeroRespondentes` | Quantas instituições responderam naquele dia |

### VIEW `vw_painel_mensal` (120 linhas, um mês por linha)

É a base mensal usada nas análises do notebook 03. A conferência com o CSV `base_mensal_integrada.csv` (notebook 02) dá diferença máxima de 0,0001.

| Coluna | Unidade | Como é calculada |
|---|---|---|
| `mes` | mês | Mês de referência |
| `dolar_medio` | R$ por US$ | Média do `dolar` nos dias úteis do mês |
| `dias_com_cotacao` | dias | Quantos dias úteis tiveram cotação |
| `selic_meta_fim_mes` | % a.a. | `selic_meta` no último dia do mês |
| `ipca_mensal` | % | Igual à tabela `ipca_mensal` |
| `ipca_12m` | % | Igual à tabela `ipca_mensal` |
| `expectativa_ipca_12m` | % | Média da expectativa do Focus nos dias do mês |
| `juro_real_ex_ante` | p.p. | `selic_meta_fim_mes − expectativa_ipca_12m`: o juro real que o mercado espera |
| `juro_real_observado` | p.p. | `selic_meta_fim_mes − ipca_12m`: o juro real com a inflação que já aconteceu |

## Arquivos em `dados/tratados/`

| Arquivo | Linhas | Colunas | Observação |
|---|---|---|---|
| `dolar_diario.csv` | 2.510 | `data`, `dolar` | Origem da tabela `cambio_diario` |
| `selic_diaria.csv` | 3.653 | `data`, `selic_meta` | Origem da tabela `selic_diaria` |
| `ipca_mensal.csv` | 142 | `mes`, `ipca_12m`, `ipca_mensal` | Origem da tabela `ipca_mensal` |
| `focus_diario.csv` | 2.510 | `data`, `expectativa_ipca_12m`, `respondentes` | Origem da tabela `expectativa_focus` |
| `base_diaria_dolar_selic.csv` | 2.510 | `data`, `dolar`, `selic_meta` | Merge `inner` de dólar e Selic, só dias úteis |
| `base_mensal_integrada.csv` | 120 | ver abaixo | Base mensal feita em Pandas no notebook 01 |

Colunas de `base_mensal_integrada.csv` que não estão na VIEW:

| Coluna | Unidade | Descrição |
|---|---|---|
| `dolar_fim_mes` | R$ por US$ | Dólar no último dia útil do mês |
| `dias_pesquisa_focus` | dias | Quantos dias do mês tiveram pesquisa Focus |

## Arquivos em `dados/brutos/`

Respostas das APIs sem alteração. O SGS limita cada consulta a 10 anos, então dólar e Selic vêm em duas janelas (2016–2020 e 2021–2025).

| Arquivo | Fonte |
|---|---|
| `sgs_1_dolar_ptax_2016_2020.json`, `sgs_1_dolar_ptax_2021_2025.json` | SGS 1 |
| `sgs_432_meta_selic_2016_2020.json`, `sgs_432_meta_selic_2021_2025.json` | SGS 432 |
| `sidra_1737_ipca.json` | SIDRA 1737 |
| `focus_ipca_12m.json` | Focus |
| `coleta.json` | URL, data da coleta e formato de cada requisição |
