-- Projeto Final · Grupo 09 · Dólar, Selic e inflação
-- Consultas do notebook 02_etl_sql.ipynb, rodadas no banco dados/projeto.db (SQLite).
-- Este arquivo é gerado pelo notebook; para mudar uma consulta, mude no notebook e rode de novo.
-- Q1. Os 10 dias com a maior cotação do dólar PTAX (R$ por US$) entre 2016 e 2025.
SELECT data, dolar
FROM cambio_diario
WHERE data BETWEEN '2016-01-01' AND '2025-12-31'
ORDER BY dolar DESC
LIMIT 10;

-- Q2. Resumo anual do dólar: média, mínimo, máximo e amplitude (máx − mín), em R$.
--     HAVING filtra os grupos depois da agregação: só anos com amplitude acima de R$ 0,50.
SELECT strftime('%Y', data)              AS ano,
       COUNT(*)                          AS dias_com_cotacao,
       ROUND(AVG(dolar), 4)              AS dolar_medio,
       MIN(dolar)                        AS dolar_min,
       MAX(dolar)                        AS dolar_max,
       ROUND(MAX(dolar) - MIN(dolar), 4) AS amplitude
FROM cambio_diario
GROUP BY ano
HAVING MAX(dolar) - MIN(dolar) > 0.5
ORDER BY ano;

-- Q3. JOIN entre três tabelas pela chave data: dólar × meta Selic × expectativa Focus.
--     O INNER JOIN mantém só os dias presentes nas três; a contagem por ano mostra a cobertura.
SELECT strftime('%Y', c.data)                AS ano,
       COUNT(*)                              AS dias_nas_tres_tabelas,
       ROUND(AVG(c.dolar), 4)                AS dolar_medio,
       ROUND(AVG(s.selic_meta), 2)           AS selic_media,
       ROUND(AVG(f.expectativa_ipca_12m), 2) AS expectativa_ipca_media
FROM cambio_diario AS c
JOIN selic_diaria      AS s ON s.data = c.data
JOIN expectativa_focus AS f ON f.data = c.data
GROUP BY ano
ORDER BY ano;

-- Q4. Qualidade: dias da Selic sem cotação do dólar (chave sem correspondência).
--     LEFT JOIN + IS NULL encontra as datas que existem só na tabela da esquerda.
--     strftime('%w') devolve o dia da semana (0 = domingo, 6 = sábado).
SELECT CASE WHEN strftime('%w', s.data) IN ('0', '6') THEN 'fim de semana'
            ELSE 'dia útil sem pregão (feriado)' END AS tipo_de_dia,
       COUNT(*) AS dias_sem_cotacao
FROM selic_diaria AS s
LEFT JOIN cambio_diario AS c ON c.data = s.data
WHERE c.data IS NULL
GROUP BY tipo_de_dia;

-- Q5. Qualidade: linhas, valores nulos e chaves duplicadas em cada tabela.
--     COUNT(*) - COUNT(coluna) conta os nulos; COUNT(*) - COUNT(DISTINCT chave) conta as chaves repetidas.
SELECT 'cambio_diario' AS tabela, COUNT(*) AS linhas,
       COUNT(*) - COUNT(dolar) AS nulos, COUNT(*) - COUNT(DISTINCT data) AS chaves_duplicadas
FROM cambio_diario
UNION ALL
SELECT 'selic_diaria', COUNT(*), COUNT(*) - COUNT(selic_meta), COUNT(*) - COUNT(DISTINCT data)
FROM selic_diaria
UNION ALL
SELECT 'ipca_mensal', COUNT(*), (COUNT(*) - COUNT(ipca_mensal)) + (COUNT(*) - COUNT(ipca_12m)),
       COUNT(*) - COUNT(DISTINCT mes)
FROM ipca_mensal
UNION ALL
SELECT 'expectativa_focus', COUNT(*), COUNT(*) - COUNT(expectativa_ipca_12m), COUNT(*) - COUNT(DISTINCT data)
FROM expectativa_focus;

-- Q6. Mudanças da meta Selic: dias em que a meta é diferente da do dia anterior.
--     LAG() é uma função de janela que traz o valor da linha anterior na ordem das datas.
WITH com_anterior AS (
    SELECT data,
           selic_meta,
           LAG(selic_meta) OVER (ORDER BY data) AS meta_anterior
    FROM selic_diaria
)
SELECT data,
       meta_anterior,
       selic_meta                                          AS nova_meta,
       ROUND(selic_meta - meta_anterior, 2)                AS variacao_pp,
       CASE WHEN selic_meta > meta_anterior THEN 'alta' ELSE 'corte' END AS decisao
FROM com_anterior
WHERE meta_anterior IS NOT NULL
  AND selic_meta <> meta_anterior
ORDER BY data;

-- Q7. Número de altas e de cortes da Selic por ano e a variação total no ano, em pontos percentuais.
WITH mudancas AS (
    SELECT data,
           selic_meta - LAG(selic_meta) OVER (ORDER BY data) AS variacao
    FROM selic_diaria
)
SELECT strftime('%Y', data)                        AS ano,
       SUM(CASE WHEN variacao > 0 THEN 1 ELSE 0 END) AS altas,
       SUM(CASE WHEN variacao < 0 THEN 1 ELSE 0 END) AS cortes,
       ROUND(SUM(variacao), 2)                     AS variacao_total_pp,
       (SELECT selic_meta FROM selic_diaria s2
         WHERE s2.data = strftime('%Y', m.data) || '-12-31') AS meta_em_31_dez
FROM mudancas AS m
WHERE variacao IS NOT NULL AND variacao <> 0
GROUP BY ano
ORDER BY ano;

-- Q8. Juro real ex-ante (meta Selic − IPCA esperado pelo Focus para 12 meses), média por ano,
--     com uma classificação feita com CASE.
SELECT strftime('%Y', f.data)                                 AS ano,
       ROUND(AVG(s.selic_meta), 2)                            AS selic_media,
       ROUND(AVG(f.expectativa_ipca_12m), 2)                  AS ipca_esperado_medio,
       ROUND(AVG(s.selic_meta - f.expectativa_ipca_12m), 2)  AS juro_real_ex_ante,
       CASE
           WHEN AVG(s.selic_meta - f.expectativa_ipca_12m) >= 6 THEN 'muito apertada'
           WHEN AVG(s.selic_meta - f.expectativa_ipca_12m) >= 4 THEN 'apertada'
           WHEN AVG(s.selic_meta - f.expectativa_ipca_12m) >= 2 THEN 'neutra'
           ELSE 'estimulativa'
       END                                                    AS politica_monetaria
FROM expectativa_focus AS f
JOIN selic_diaria AS s ON s.data = f.data
GROUP BY ano
ORDER BY ano;

-- Q9. Meses por ano em que o IPCA de 12 meses passou de 4,5% e o maior valor do ano.
SELECT strftime('%Y', mes)                                   AS ano,
       SUM(CASE WHEN ipca_12m > 4.5 THEN 1 ELSE 0 END)      AS meses_acima_de_4_5,
       MAX(ipca_12m)                                         AS ipca_12m_maximo,
       MIN(ipca_12m)                                         AS ipca_12m_minimo
FROM ipca_mensal
WHERE mes BETWEEN '2016-01-01' AND '2025-12-01'
GROUP BY ano
ORDER BY ano;

-- VIEW final: painel mensal com as quatro fontes juntas pela chave mes (AAAA-MM-01).
CREATE VIEW vw_painel_mensal AS
WITH selic_mes AS (          -- meta em vigor no último dia de cada mês
    SELECT strftime('%Y-%m-01', data) AS mes, selic_meta
    FROM selic_diaria
    WHERE data IN (SELECT MAX(data) FROM selic_diaria GROUP BY strftime('%Y-%m', data))
),
dolar_mes AS (               -- média do dólar no mês
    SELECT strftime('%Y-%m-01', data) AS mes,
           ROUND(AVG(dolar), 4) AS dolar_medio,
           COUNT(*)             AS dias_com_cotacao
    FROM cambio_diario
    GROUP BY mes
),
focus_mes AS (               -- média da expectativa do Focus no mês
    SELECT strftime('%Y-%m-01', data) AS mes,
           ROUND(AVG(expectativa_ipca_12m), 4) AS expectativa_ipca_12m
    FROM expectativa_focus
    GROUP BY mes
)
SELECT s.mes,
       d.dolar_medio,
       d.dias_com_cotacao,
       s.selic_meta                                  AS selic_meta_fim_mes,
       i.ipca_mensal,
       i.ipca_12m,
       f.expectativa_ipca_12m,
       ROUND(s.selic_meta - f.expectativa_ipca_12m, 2) AS juro_real_ex_ante,
       ROUND(s.selic_meta - i.ipca_12m, 2)             AS juro_real_observado
FROM selic_mes AS s
LEFT JOIN dolar_mes   AS d ON d.mes = s.mes
LEFT JOIN ipca_mensal AS i ON i.mes = s.mes
LEFT JOIN focus_mes   AS f ON f.mes = s.mes;

-- Q10. Leitura da VIEW: os 120 meses do painel e a checagem de meses incompletos.
SELECT *
FROM vw_painel_mensal
ORDER BY mes;
