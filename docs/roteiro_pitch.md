# Roteiro do pitch (sugestão)

Sugestão de fala para o vídeo de 5 a 7 minutos, com os 4 integrantes. Cada um ajusta as palavras ao seu jeito; o importante é manter os números e o tempo. Os slides estão em `pitch_slides.pdf` (11 slides).

**Tempo total previsto:** cerca de 6 minutos.

| Parte | Quem | Slides | Tempo |
|---|---|---|---|
| 1. Abertura, pergunta e dados | Luiz | 1 a 4 | 1min30 |
| 2. Pipeline | Marcos | 5 | 1min15 |
| 3. Selic e inflação | Pedro | 6 a 8 | 1min45 |
| 4. Dólar, recomendações e fechamento | João | 9 a 11 | 1min30 |

Dica para a gravação: cada um grava a sua parte com a câmera ligada e o slide compartilhado; depois é só juntar na ordem. Ensaiem uma vez com cronômetro.

---

## 1. Luiz · slides 1 a 4 · 1min30

**Slide 1 (título):** "Olá, nós somos o Grupo 09: Luiz, Marcos, Pedro e João. Nosso projeto olha dez anos de dólar, Selic e inflação no Brasil, de 2016 a 2025."

**Slide 2 (pergunta e público):** "A pergunta que guiou o trabalho foi: como a Selic reagiu à inflação nos últimos dez anos, e o dólar acompanhou? Pensamos em quem decide entre investir na renda fixa, pegar um financiamento ou comprar dólar, e ouve toda semana que o Copom subiu os juros ou que o dólar disparou."

**Slide 3 (Big Idea):** "A nossa conclusão em uma frase: o Copom sobe a Selic depois que a inflação já subiu, e o dólar não obedece aos juros. Quem espera o Banco Central para se proteger da inflação chega atrasado."

**Slide 4 (dados):** "Usamos quatro fontes públicas, todas por API: o dólar PTAX e a meta da Selic do Banco Central, o IPCA direto do IBGE, que é quem calcula o índice, e as expectativas do Boletim Focus. Dados coletados em 6 de dezembro de 2026. Agora o Marcos mostra como juntamos tudo."

## 2. Marcos · slide 5 · 1min15

**Slide 5 (pipeline):** "O pipeline tem quatro etapas. Primeiro, extraímos das APIs e guardamos as respostas sem alteração, junto com a URL e a data da coleta. Como o Banco Central só entrega dez anos por consulta, buscamos dólar e Selic em duas janelas e juntamos com concat.

Depois limpamos tipos e datas e juntamos as fontes. Cada merge foi auditado com indicator e validate. Por exemplo, o merge outer do dólar com a Selic mostra 1.143 dias sem cotação: 1.044 fins de semana e 99 feriados. No inner ficam os 2.510 dias úteis.

Em seguida carregamos tudo num banco SQLite com quatro tabelas, fizemos dez consultas em SQL e montamos uma VIEW mensal com 120 meses. Conferimos essa VIEW com a base feita no Pandas, e a diferença máxima foi de 0,0001. Com a base pronta, o Pedro mostra o que ela revela."

## 3. Pedro · slides 6 a 8 · 1min45

**Slide 6 (Selic e inflação):** "Aqui estão a Selic e o IPCA de 12 meses. Repare em 2020 e 2021: o IPCA passou da meta de 4,5% em dezembro de 2020, e a primeira alta da Selic só veio em março de 2021, três meses depois."

**Slide 7 (correlação por defasagem):** "Medimos isso de forma sistemática. A correlação entre Selic e IPCA no mesmo mês é só 0,35. Quando comparamos a Selic com o IPCA de oito meses antes, ela sobe para 0,64. Já com a inflação esperada pelo Focus, a correlação chega a 0,78 com três meses. Ou seja, o Copom olha mais para a inflação esperada do que para a que já aconteceu."

**Slide 8 (juro real):** "E o juro real, que é a Selic menos a inflação esperada, ficou positivo em 89% dos 120 meses. A exceção foi de meados de 2020 a meados de 2021, na pandemia. Em 2025 ele chegou perto de 10 pontos, um dos maiores do período. O João mostra agora o que aconteceu com o dólar."

## 4. João · slides 9 a 11 · 1min30

**Slide 9 (dólar):** "Muita gente acha que juro alto segura o dólar. Nos nossos dados, a correlação entre Selic e dólar foi de 0,02, praticamente zero. O dólar mudou de patamar em 2020: a mediana passou de R$ 3,94 em 2019 para R$ 5,29, e não voltou, mesmo com a Selic em 15% em 2025."

**Slide 10 (recomendações e limitações):** "Por isso, três recomendações. Acompanhe a expectativa de inflação do Focus, não só a decisão do Copom. Não use a Selic para prever o dólar. E compare a Selic com a inflação esperada antes de investir ou tomar crédito, porque o que pesa é o juro real. As limitações: correlação não é causa, resumimos dados diários por mês, são só dez anos com o choque da pandemia, e o dólar depende de fatores que não estão na base, como os juros dos Estados Unidos."

**Slide 11 (encerramento):** "O código, os dados e os notebooks estão no repositório do grupo, no GitHub. Obrigado!"
