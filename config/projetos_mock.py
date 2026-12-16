"""Dashboard de controle de projetos — MOCKUP com dados ilustrativos.

Nenhum número aqui é real: servem só para validar o desenho do painel.
A página mostra o aviso "Mockup · dados ilustrativos". Quando houver um
cadastro de projetos, troque estas constantes por consultas ao banco.

Cores dos gráficos (validadas com o validador de paleta da skill dataviz):
- série única: verde institucional #1e7f45;
- saúde dos projetos: paleta de status (bom, atenção, crítico) sempre com
  ícone e rótulo, nunca só a cor.
"""


# Execução orçamentária acumulada (R$ milhões), usada no indicador de execução financeira
PLANEJADO = [0.2, 0.5, 0.9, 1.3, 1.7, 2.1, 2.5, 2.9, 3.3, 3.7, 4.1, 4.5]
EXECUTADO = [0.1, 0.3, 0.6, 0.9, 1.2, 1.5, 1.9, 2.2, 2.5, 2.8, 3.0]  # até o mês atual

ETAPAS = [
    ("Prospecção de demanda", 22),
    ("Proposta em elaboração", 15),
    ("Em execução", 38),
    ("Concluído", 19),
    ("Transferido ou licenciado", 6),
]
EIXOS = [
    ("Capacidades institucionais", 6),
    ("Inteligência territorial", 9),
    ("Pesquisa e soluções", 14),
    ("Empreendedorismo", 5),
    ("PI e transferência", 4),
]
FONTES = [  # R$ mil
    ("Empresas parceiras", 1800),
    ("Fundação de amparo", 1200),
    ("Poder público", 900),
    ("Recursos próprios", 600),
]
SAUDE = [
    {"chave": "bom", "rotulo": "No prazo", "total": 24, "cor": "#0aac23", "icone": "ok"},
    {"chave": "atencao", "rotulo": "Atenção", "total": 9, "cor": "#fbb315", "icone": "alerta"},
    {"chave": "critico", "rotulo": "Atrasado", "total": 5, "cor": "#dc3c3d", "icone": "x"},
]
# (título, campus, eixo, parceiro, execução física %, situação, entrega,
#  valor R$ mil, prazo decorrido %)
PROJETOS = [
    ("Rastreabilidade do mel de abelhas nativas", "Caxias", "Pesquisa e soluções", "Cooperativa", 72, "bom", "T1/2027", 180, 65),
    ("Plataforma de gestão escolar municipal", "Timon", "Inteligência territorial", "Prefeitura", 88, "bom", "T4/2026", 240, 85),
    ("Secador solar para pequenos produtores", "Monte Castelo", "Pesquisa e soluções", "Empresa", 45, "atencao", "T2/2027", 320, 60),
    ("Caracterização de resíduos da siderurgia", "Açailândia", "Pesquisa e soluções", "Empresa", 30, "critico", "T1/2027", 410, 72),
    ("Incubação de startups de base tecnológica", "Imperatriz", "Empreendedorismo", "Rede de incubadoras", 60, "bom", "T3/2027", 150, 50),
    ("Licenciamento de compósito cerâmico", "Monte Castelo", "PI e transferência", "Empresa", 52, "atencao", "T2/2027", 90, 64),
    ("Monitoramento hídrico em comunidades rurais", "Codó", "Inteligência territorial", "Poder público", 64, "bom", "T2/2027", 210, 55),
    ("Formação de agentes locais de inovação", "Santa Inês", "Capacidades institucionais", "Terceiro setor", 40, "atencao", "T3/2027", 75, 52),
]


def _moeda_mi(valor):
    return f"R$ {valor:.1f} mi".replace(".", ",")


def _barras(itens, formato=str):
    maior = max(v for _, v in itens)
    return [
        {"rotulo": r, "valor": v, "texto": formato(v), "largura": round(100 * v / maior, 1)}
        for r, v in itens
    ]


def dashboard_projetos():
    ativos = dict(ETAPAS)["Em execução"]
    captado = sum(v for _, v in FONTES) / 1000
    executado = EXECUTADO[-1]
    saude_total = sum(s["total"] for s in SAUDE)
    saude = [
        {**s, "pct": round(100 * s["total"] / saude_total)} for s in SAUDE
    ]
    saude_por_chave = {s["chave"]: s for s in SAUDE}
    projetos = [
        {
            "titulo": t, "campus": c, "eixo": e, "parceiro": p, "execucao": x,
            "saude": saude_por_chave[s], "entrega": d, "valor": f"R$ {v} mil",
            "decorrido": dec, "atraso_pp": dec - x,
        }
        for t, c, e, p, x, s, d, v, dec in sorted(
            PROJETOS, key=lambda r: (r[6].split("/")[1], r[6].split("/")[0])
        )
    ]
    return {
        "kpis": {
            "ativos": ativos,
            "captado": _moeda_mi(captado),
            "executado": _moeda_mi(executado),
            "execucao_pct": round(100 * executado / captado),
            "execucao_meta_pct": round(100 * PLANEJADO[len(EXECUTADO) - 1] / captado),
            "parceiros": 27,
            "atrasados": saude_por_chave["critico"]["total"],
        },
        "etapas": _barras(ETAPAS),
        "eixos": _barras(EIXOS),
        "fontes": _barras(FONTES, lambda v: f"R$ {v / 1000:.1f} mi".replace(".", ",")),
        "saude": saude,
        "saude_total": saude_total,
        "projetos": projetos,
        "maiores_desvios": sorted(
            (p for p in projetos if p["execucao"] < p["decorrido"]),
            key=lambda p: p["execucao"] - p["decorrido"],
        )[:3],
    }
