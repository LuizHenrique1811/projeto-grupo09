"""Gera os documentos da entrega final em docs/: o diagrama do pipeline (PNG),
o resumo executivo (PDF, 1 página) e os slides do pitch (PDF).

Rode depois dos três notebooks, a partir da raiz do projeto:
    python docs/gerar_documentos.py
"""
import sqlite3
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

RAIZ = Path(__file__).resolve().parent.parent
DOCS, FIGURAS = RAIZ / "docs", RAIZ / "figuras"
AZUL, VERMELHO, CINZA = "#2b6cb0", "#c53030", "#4a5568"
REPO = "github.com/LuizHenrique1811/projeto-grupo09"
INTEGRANTES = ["Luiz Henrique Cunha Siqueira", "Marcos Paulo Moreira Damascena",
               "Pedro Henrique Matias Echebarria", "João Paulo Arantes"]
BIG_IDEA = ("O Copom sobe a Selic depois que a inflação já subiu, e o dólar não obedece aos juros: "
            "quem espera o Banco Central para se proteger da inflação chega atrasado.")


# ---------------------------------------------------------------- números da VIEW
with sqlite3.connect(RAIZ / "dados" / "projeto.db") as con:
    meses = con.execute("SELECT COUNT(*) FROM vw_painel_mensal").fetchone()[0]
    pos = con.execute("SELECT AVG(juro_real_ex_ante > 0) * 100 FROM vw_painel_mensal").fetchone()[0]


# ---------------------------------------------------------------- diagrama do pipeline
def caixa(ax, x, y, w, h, titulo, texto, cor):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", facecolor=cor, edgecolor="none", alpha=0.15))
    ax.text(x + w / 2, y + h - 0.06, titulo, ha="center", va="top", fontsize=12, fontweight="bold", color=cor)
    ax.text(x + w / 2, y + h - 0.2, texto, ha="center", va="top", fontsize=9, color="black", linespacing=1.5)


def seta(ax, x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops={"arrowstyle": "-|>", "color": CINZA, "lw": 1.5})


def desenhar_pipeline(ax):
    ax.set_xlim(0, 5.2)
    ax.set_ylim(0, 1.25)
    ax.axis("off")
    etapas = [
        ("1. Fontes (APIs)", "SGS 1: dólar PTAX\nSGS 432: meta Selic\nSIDRA 1737: IPCA (IBGE)\nFocus: IPCA esperado", "#2f855a"),
        ("2. Extrair", "requests + JSON\ndados/brutos/\ncoleta.json com URL\ne data da coleta", AZUL),
        ("3. Transformar", "datas e números\nduplicados e ausentes\nchave mensal (MS)\nmerge, concat, join", "#805ad5"),
        ("4. Carregar (SQL)", "dados/projeto.db\n4 tabelas tipadas\n10 consultas\nVIEW vw_painel_mensal", "#dd6b20"),
        ("5. Analisar", "5 perguntas\nhipóteses e status\n6 gráficos em figuras/\npainel e pitch", VERMELHO),
    ]
    for i, (titulo, texto, cor) in enumerate(etapas):
        x = 0.05 + i * 1.03
        caixa(ax, x, 0.25, 0.9, 0.85, titulo, texto, cor)
        if i < len(etapas) - 1:
            seta(ax, x + 0.92, 0.67, x + 1.06, 0.67)
    ax.text(0.05, 0.08, "Notebooks: 01_extracao_integracao (etapas 2 e 3) · 02_etl_sql (etapa 4) · "
            "03_eda_visualizacao (etapa 5)", fontsize=9, color=CINZA)


fig, ax = plt.subplots(figsize=(14, 4))
desenhar_pipeline(ax)
ax.set_title("Fluxo do pipeline: da API ao painel", fontsize=14, loc="left")
fig.tight_layout()
fig.savefig(DOCS / "diagrama_pipeline.png", dpi=150)
plt.close(fig)


# ---------------------------------------------------------------- resumo executivo
def bloco(fig, x, y, titulo, linhas, largura=95, tamanho=9.5, recuo="   "):
    fig.text(x, y, titulo, fontsize=11.5, fontweight="bold", color=AZUL, va="top")
    texto = "\n".join(textwrap.fill(l, largura, subsequent_indent=recuo) for l in linhas)
    fig.text(x, y - 0.022, texto, fontsize=tamanho, va="top", linespacing=1.45)
    n_linhas = texto.count("\n") + 1
    altura_linha = tamanho * 1.2 * 1.45 / 72 / fig.get_figheight()
    return y - 0.022 - n_linhas * altura_linha - 0.022  # topo do próximo bloco


with PdfPages(DOCS / "resumo_executivo.pdf") as pdf:
    fig = plt.figure(figsize=(8.27, 11.69))  # A4
    fig.text(0.06, 0.965, "Dólar, Selic e inflação no Brasil (2016–2025)", fontsize=17, fontweight="bold", va="top")
    fig.text(0.06, 0.94, "Resumo executivo · Projeto Final de Data Science · Grupo 09 · UniEVANGÉLICA",
             fontsize=9.5, color=CINZA, va="top")
    fig.text(0.06, 0.92, " · ".join(INTEGRANTES), fontsize=8, color=CINZA, va="top")
    bloco(fig, 0.06, 0.895, "Big Idea", [BIG_IDEA], tamanho=10.5, recuo="")
    for i, nome in enumerate(["fig2_selic_e_inflacao.png", "fig4_selic_x_dolar.png"]):
        ax = fig.add_axes([0.04 + i * 0.47, 0.62, 0.45, 0.22])
        ax.imshow(plt.imread(FIGURAS / nome))
        ax.axis("off")
    y = bloco(fig, 0.06, 0.645, "O que os dados mostram", [
        "• A Selic reage à inflação com atraso: a correlação com o IPCA de 12 meses é 0,35 no mesmo mês e chega "
        "a 0,64 com 8 meses de defasagem. Em 2020–2021, a primeira alta veio 3 meses depois de o IPCA passar de 4,5%.",
        "• O Copom acompanha mais a inflação esperada (Boletim Focus) do que a medida: r = 0,78 já com 3 meses.",
        f"• O juro real esperado (Selic − IPCA esperado) foi positivo em {pos:.0f}% dos {meses} meses; "
        "só 2020 e 2021 ficaram perto de zero ou negativos, e 2025 chegou perto de 10 pontos.",
        "• Juro alto não segurou o dólar: a correlação entre Selic e dólar é 0,02. O dólar mudou de patamar em 2020 "
        "(mediana de R\\$ 3,94 em 2019 para R\\$ 5,29) e não voltou, mesmo com a Selic a 15% em 2025.",
    ])
    y = bloco(fig, 0.06, y, "Recomendações para o público", [
        "1. Acompanhe a expectativa de inflação do Focus, e não só a decisão do Copom: quando ela sobe, a Selic "
        "tende a subir nos meses seguintes.",
        "2. Não use a Selic para prever o dólar: em 10 anos, os dois não andaram juntos.",
        "3. Compare a Selic com a inflação esperada antes de decidir entre investir ou tomar crédito: "
        "o que pesa é o juro real.",
    ])
    y = bloco(fig, 0.06, y, "Limitações", [
        "• Correlação não é causa: o Copom olha muitas outras variáveis, que a base não isola.",
        "• As séries diárias foram resumidas por mês, o que esconde movimentos de poucos dias.",
        "• São só 10 anos, com o choque da pandemia pesando nas correlações.",
        "• O dólar depende de fatores fora da base, como os juros dos EUA e o risco fiscal.",
    ])
    assert y > 0.08, f"texto do resumo passou da página (y={y:.3f})"
    fig.text(0.06, 0.055, "Fontes: Banco Central do Brasil (SGS 1 e 432; Boletim Focus, API Olinda) e IBGE (SIDRA, "
             "tabela 1737), coletadas em 06/12/2026.\n"
             f"Código e dados: {REPO}", fontsize=7.5, color=CINZA, va="top", linespacing=1.4)
    pdf.savefig(fig)
    plt.close(fig)


# ---------------------------------------------------------------- slides do pitch
def slide(titulo, subtitulo=None):
    fig = plt.figure(figsize=(13.33, 7.5))
    fig.patch.set_facecolor("white")
    fig.add_artist(plt.Rectangle((0, 0.965), 1, 0.035, color=AZUL, transform=fig.transFigure))
    fig.text(0.05, 0.9, titulo, fontsize=26, fontweight="bold", va="top")
    if subtitulo:
        fig.text(0.05, 0.815, subtitulo, fontsize=15, color=CINZA, va="top")
    return fig


def imagem(fig, nome, ret):
    ax = fig.add_axes(ret)
    ax.imshow(plt.imread(nome))
    ax.axis("off")


def topicos(fig, linhas, x=0.06, y=0.72, tamanho=18, largura=70):
    texto = "\n\n".join(textwrap.fill(l, largura) for l in linhas)
    fig.text(x, y, texto, fontsize=tamanho, va="top", linespacing=1.3)


slides = []
f = slide("Dólar, Selic e inflação:\no que 10 anos de dados mostram")
fig_txt = "\n".join(INTEGRANTES)
f.text(0.05, 0.5, fig_txt, fontsize=17, va="top", linespacing=1.6)
f.text(0.05, 0.1, "Projeto Final de Data Science · Grupo 09 · Engenharia de Software · UniEVANGÉLICA",
       fontsize=13, color=CINZA)
slides.append(f)

f = slide("A pergunta", "Como a Selic reagiu à inflação nos últimos 10 anos, e o dólar acompanhou?")
topicos(f, ["Para quem: quem decide entre investir na renda fixa, pegar um financiamento ou comprar dólar, "
            "e ouve toda semana \"o Copom subiu os juros\" e \"o dólar disparou\".",
            "Período: janeiro de 2016 a dezembro de 2025, 120 meses."], y=0.66)
slides.append(f)

f = slide("Big Idea")
f.text(0.06, 0.62, textwrap.fill(BIG_IDEA, 48), fontsize=30, va="top", color=AZUL, linespacing=1.4)
slides.append(f)

f = slide("Os dados", "Quatro fontes públicas, de dois publicadores, coletadas pelas APIs em 06/12/2026")
topicos(f, ["Banco Central, SGS 1: dólar PTAX de venda, diário",
            "Banco Central, SGS 432: meta da Selic definida pelo Copom, diária",
            "IBGE, SIDRA tabela 1737: IPCA do mês e acumulado em 12 meses",
            "Banco Central, Boletim Focus: IPCA esperado para os 12 meses seguintes"], y=0.68)
slides.append(f)

f = slide("Do dado bruto ao painel")
ax = f.add_axes([0.03, 0.15, 0.94, 0.6])
desenhar_pipeline(ax)
slides.append(f)

f = slide("1. A Selic sobe depois da inflação")
imagem(f, FIGURAS / "fig2_selic_e_inflacao.png", [0.05, 0.03, 0.9, 0.76])
slides.append(f)

f = slide("2. O atraso tem tamanho: cerca de 8 meses")
imagem(f, FIGURAS / "fig3_correlacao_por_defasagem.png", [0.05, 0.03, 0.9, 0.76])
slides.append(f)

f = slide("3. O juro real ficou alto quase o tempo todo")
imagem(f, FIGURAS / "fig5_juro_real_por_ano.png", [0.05, 0.03, 0.9, 0.76])
slides.append(f)

f = slide("4. Juro alto não segurou o dólar")
imagem(f, FIGURAS / "fig4_selic_x_dolar.png", [0.01, 0.06, 0.5, 0.7])
imagem(f, FIGURAS / "fig6_dolar_por_ano.png", [0.5, 0.06, 0.5, 0.7])
slides.append(f)

f = slide("O que fazer com isso")
topicos(f, ["1. Acompanhe a inflação esperada (Focus), não só o Copom: a Selic vem depois.",
            "2. Não use a Selic para prever o dólar.",
            "3. Olhe o juro real (Selic − inflação esperada) antes de investir ou tomar crédito."], y=0.72, largura=75)
f.text(0.06, 0.25, "Limitações: correlação não é causa · dados mensais · só 10 anos, com a pandemia no meio · "
       "o dólar depende de fatores fora da base", fontsize=13, color=CINZA)
slides.append(f)

f = slide("Obrigado!")
f.text(0.05, 0.6, "Perguntas?", fontsize=30, color=AZUL, va="top")
f.text(0.05, 0.4, f"Código, dados e notebooks: {REPO}", fontsize=17, va="top")
slides.append(f)

with PdfPages(DOCS / "pitch_slides.pdf") as pdf:
    for f in slides:
        pdf.savefig(f)
        plt.close(f)

print("gerados:", [p.name for p in sorted(DOCS.glob("*")) if p.suffix in {".png", ".pdf"}])
