# Teste visual do estilo com DADOS SINTETICOS (nao sao resultados).
import json, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, sys.argv[1])
from src.viz.style import aplicar_estilo, formatador_br, rodape
root = sys.argv[1]; out = sys.argv[2]
T = aplicar_estilo()
cat = T["categorical"]["light"]; reg = T["entidades"]["regiao"]
br = formatador_br(1)
cm = 1/2.54
fig, axs = plt.subplots(1, 3, figsize=(17.5*cm, 5.6*cm), constrained_layout=True)
# A: linhas por regiao, 2025 tracejado
anos = [2022, 2023, 2024, 2025]
synth = {"Sudeste": [6.1,6.3,6.4,5.2], "Nordeste": [5.0,5.3,5.5,4.6], "Sul": [7.0,7.1,7.3,6.0]}
ax = axs[0]
for r, ys in synth.items():
    c = cat[reg[r]-1]
    ax.plot(anos[:3], ys[:3], color=c, marker="o")
    ax.plot(anos[2:], ys[2:], color=c, ls="--", alpha=.45)
    ax.text(2025.12, ys[3], r, color=T["text"]["light"]["secondary"], fontsize=6.5, va="center")
ax.set_xticks(anos); ax.set_xlim(2021.8, 2025.9); ax.yaxis.set_major_formatter(br)
ax.set_title("Linhas: 2025 sinalizado"); ax.set_ylabel("Valor sintetico")
# B: barras com celula suprimida
ax = axs[1]; cats = ["Norte","Nordeste","Centro-Oeste","Sudeste","Sul"]; vals=[None,3.2,2.4,4.1,3.6]
for i,(k,v) in enumerate(zip(cats,vals)):
    if v is None:
        sp = T["special"]["suprimido"]
        ax.bar(i, 4.2*sp["altura_relativa_eixo"], color=sp["fill"], hatch=sp["hatch"], edgecolor=sp["edge"], linewidth=.6)
        ax.text(i, 0.35, "n<10", ha="center", fontsize=6, color=T["text"]["light"]["muted"])
    else:
        ax.bar(i, v, color=T["sequential"]["teal"]["500"], width=.7)
ax.set_xticks(range(5)); ax.set_xticklabels(["N","NE","CO","SE","S"]); ax.yaxis.set_major_formatter(br)
ax.set_title("Supressao na base")
# C: dot plot bruta x padronizada com IC
ax = axs[2]; y = range(5); b=[4.8,5.6,5.1,6.2,5.9]; p=[5.0,5.3,5.2,5.8,5.6]
ax.errorbar(b, [i+.12 for i in y], xerr=.5, fmt="o", color=T["text"]["light"]["muted"], mfc="white", label="Bruta")
ax.errorbar(p, [i-.12 for i in y], xerr=.45, fmt="o", color=cat[0], label="Padronizada")
ax.set_yticks(list(y)); ax.set_yticklabels(cats); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(br); ax.legend(loc="lower right"); ax.set_title("IC: bruta x padronizada")
rodape(fig, T)
fig.savefig(out)
print("ok", out)
