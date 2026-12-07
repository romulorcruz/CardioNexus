"""Geometria e tipografia do pôster sobre o template A0 do Study-a-thon 2026 (33,11 × 46,81 pol).

Tudo em polegadas e pontos. As caixas do template mantêm a posição original; só as caixas e
gráficos acrescentados dentro dos cartões 4 (Resultados) e 5 (Retrato) têm geometria aqui.
"""
from pptx.dml.color import RGBColor

# Cores do tema do template (ppt/theme/theme1.xml)
CORES = {
    "navy": RGBColor(0x01, 0x0F, 0x40),      # tx1 / accent1
    "vermelho": RGBColor(0xFF, 0x4D, 0x33),  # accent2
    "azul": RGBColor(0x4A, 0x7B, 0xD0),      # accent4
    "suave": RGBColor(0x3A, 0x4A, 0x78),     # dk2
    "branco": RGBColor(0xFF, 0xFF, 0xFF),
}

# Tamanhos (pt). O template pede corpo >= 24 pt.
PT = {
    "rotulo": 28, "titulo": 54, "subtitulo_poster": 34, "autores": 34, "afiliacao": 26,
    "msg_rotulo": 30, "msg": 38, "msg_ressalva": 26,
    "corpo": 28, "picot": 24, "discussao": 26,
    "subtitulo": 26, "destaque": 88, "destaque_rotulo": 24, "destaque_detalhe": 22,
    "kpi": 48, "kpi_rotulo": 24, "retrato": 24, "nota": 20, "corpo_curto": 24,
    "valor_titulo": 24, "valor": 40, "valor_rotulo": 22,
    "grafico": 24, "legenda": 22, "referencia": 18,
}

ESPACO = {"paragrafo": 12, "picot": 2, "nota": 0}

# Caixas do template (nome da forma no slide)
CAIXA = {
    "rotulo": "Rótulo do time", "titulo": "Título", "autores": "Autores",
    "mensagem": "Mensagem principal",
    "contexto": "Texto Contexto", "pergunta": "Texto Pergunta de pesquisa",
    "metodos": "Texto Dados e métodos", "resultados": "Texto Resultados",
    "retrato": "Texto Retrato da afecção", "discussao": "Texto Discussão e limitações",
    "conclusao": "Texto Conclusão", "referencias": "Texto Referências",
    "molde": "Texto Contexto",  # caixa copiada para as caixas novas
}

# Coluna de Resultados (cartão 4) e de Retrato (cartão 5): x e largura do texto do template
RX, RW = 12.3, 8.5
QX, QW = 22.81, 8.5
G = 0.1  # gráficos começam 0,1 pol à esquerda para alinhar os rótulos das categorias ao texto

# Chave = `id` do elemento em conteudo.json["resultados"]["elementos"]; (x, y, w, h).
# Gráficos começam em RX - G. O cartão 4 vai de y = 13,6 a 43,41.
RESULTADOS = {
    "t_letalidade": (RX, 15.7, RW, 0.55),
    "letalidade": (RX - G, 16.3, RW + G, 2.8),
    "destaque": (RX, 19.45, RW, 2.1),
    "t_regiao": (RX, 21.95, RW, 0.55),
    "regiao": (RX - G, 22.5, RW + G, 2.9),
    "regiao_nota": (RX, 25.45, RW, 0.45),
    "t_perfil": (RX, 26.2, RW, 0.55),
    "perfil": (RX - G, 26.8, RW + G, 6.0),
    "t_persistencia": (RX, 33.3, RW, 0.55),
    "persistencia": (RX - G, 33.9, RW + G, 3.4),
    "persistencia_nota": (RX, 37.35, RW, 0.6),
    "fecho": (RX, 38.45, RW, 4.5),  # caixa original de Resultados, no pé do cartão
}
DESTAQUE_LARGURA = 3.9  # caixa do número em destaque; a legenda ocupa o resto da linha

RETRATO = {
    "kpi": [(QX + (i % 2) * 4.35, 15.7 + (i // 2) * 1.55, 4.15, 1.45) for i in range(4)],
    "valor_titulo": (QX, 18.9, QW, 0.45),
    "valor": [(QX + i * 4.35, 19.35, 4.15, 1.6) for i in range(2)],
    "volume": (QX - G, 21.05, QW + G, 2.25),
    "texto": (QX, 23.4, QW, 1.45),
}

REFERENCIAS = dict(y=40.8, h=2.5)  # 6 referências + 2 endereços cabem no cartão

GRAFICO_GAP = {"letalidade": 35, "regiao": 35, "perfil": 30, "persistencia": 60, "volume": 45}
