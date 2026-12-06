# Diagrama do pipeline

A imagem `diagrama_pipeline.png`, nesta pasta, é gerada por `gerar_documentos.py` e aparece no slide 5 do pitch. O mesmo fluxo em Mermaid, que o GitHub desenha direto nesta página:

```mermaid
flowchart LR
    subgraph Fontes
        A1[SGS 1<br/>dólar PTAX diário]
        A2[SGS 432<br/>meta Selic diária]
        A3[IBGE SIDRA 1737<br/>IPCA mensal]
        A4[Focus / API Olinda<br/>IPCA esperado 12m]
    end
    subgraph "Notebook 01: extrair e transformar"
        B1[dados/brutos/*.json<br/>+ coleta.json]
        B2[Limpeza: tipos, datas,<br/>vírgula decimal, nulos]
        B3[merge com indicator e validate<br/>concat das janelas SGS<br/>DataFrame.join]
        B4[dados/tratados/*.csv<br/>base diária e mensal]
    end
    subgraph "Notebook 02: carregar"
        C1[(SQLite projeto.db<br/>4 tabelas tipadas)]
        C2[10 consultas<br/>sql/consultas.sql]
        C3[VIEW vw_painel_mensal<br/>conferida com Pandas]
    end
    subgraph "Notebook 03: analisar"
        D1[Perguntas e hipóteses]
        D2[7 gráficos + painel final<br/>figuras/]
        D3[Resumo executivo e pitch<br/>docs/]
    end
    A1 & A2 & A3 & A4 --> B1 --> B2 --> B3 --> B4 --> C1
    C1 --> C2
    C1 --> C3 --> D1 --> D2 --> D3
```

## Etapas

1. **Fontes:** quatro APIs públicas, coletadas em 06/12/2026. O SGS limita cada consulta a 10 anos, então dólar e Selic vêm em duas janelas que o notebook junta com `concat`.
2. **Extrair e transformar (notebook 01):** guarda as respostas sem alteração, converte tipos, harmoniza a chave de data e faz os merges com auditoria (`indicator=True`, `validate=`). Os dias sem cotação do dólar (fins de semana e feriados) aparecem no merge `outer` e ficam fora no `inner`.
3. **Carregar (notebook 02):** cria as tabelas no SQLite com tipos e chaves primárias, roda as consultas e monta a VIEW mensal, conferida contra a base mensal do Pandas.
4. **Analisar (notebook 03):** responde às cinco perguntas, testa as hipóteses e gera os gráficos. `docs/gerar_documentos.py` monta o diagrama, o resumo executivo e os slides a partir da VIEW e das figuras.
