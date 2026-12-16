"""Certificação de Inovação dos Campi — proposta visual.

Cada campus recebe um índice de 0 a 100, soma ponderada de indicadores
comparados a uma meta (o indicador "satura" ao atingir a meta, então a
certificação mede o alcance de critérios, e não só a posição relativa).

- Software e patentes: dados reais da base de Propriedade Intelectual
  (acumulado, INPI/NIT-IFMA).
- Visitas: visitas com status "realizada" na Agenda de prospecção
  (app prospeccao), contadas pelo nome do campus.
- Projetos e parcerias: valores SIMULADOS, só para ilustrar a
  proposta, até existir uma fonte oficial para esses indicadores.

Selos: Bronze, Prata e Ouro por faixa do índice; Diamante é concedido a um
único campus, o de maior índice entre os que atingem o patamar do Diamante.
"""

from collections import Counter

from django.db.models import Count

from propriedade_intelectual.models import RegistroPI
from prospeccao.models import Visita

INDICADORES = [
    {"chave": "visitas", "cor": "#0b2236", "rotulo": "Visitas a empresas", "curto": "Visitas", "peso": 20, "meta": 30, "fonte": "agenda"},
    {"chave": "projetos", "cor": "#0f3d5c", "rotulo": "Projetos com parceiros", "curto": "Projetos", "peso": 25, "meta": 10, "fonte": "simulado"},
    {"chave": "parcerias", "cor": "#3f8fb0", "rotulo": "Parcerias formalizadas", "curto": "Parcerias", "peso": 15, "meta": 6, "fonte": "simulado"},
    {"chave": "software", "cor": "#1e7f45", "rotulo": "Registros de software", "curto": "Software", "peso": 20, "meta": 10, "fonte": "INPI"},
    {"chave": "patentes", "cor": "#7cc08f", "rotulo": "Patentes e modelos de utilidade", "curto": "Patentes", "peso": 20, "meta": 6, "fonte": "INPI"},
]

SELOS = [
    {"chave": "diamante", "nome": "Diamante", "minimo": 85, "cor": "#0f3d5c", "fundo": "#e3f4fa", "barra": "#0f3d5c", "descricao": "índice ≥ 85, único"},
    {"chave": "ouro", "nome": "Ouro", "minimo": 65, "cor": "#7a5a12", "fundo": "#fff3d6", "barra": "#a87a22", "descricao": "índice ≥ 65"},
    {"chave": "prata", "nome": "Prata", "minimo": 45, "cor": "#4f5a66", "fundo": "#eef1f4", "barra": "#6f7b88", "descricao": "índice ≥ 45"},
    {"chave": "bronze", "nome": "Bronze", "minimo": 25, "cor": "#7e4a22", "fundo": "#fbeee3", "barra": "#8a5226", "descricao": "índice ≥ 25"},
]

# Valores simulados (projetos, parcerias) — apenas ilustrativos.
SIMULADOS = {
    "Monte Castelo": (12, 7),
    "Caxias": (8, 6),
    "Imperatriz": (9, 5),
    "Araioses": (6, 3),
    "Açailândia": (7, 4),
    "Codó": (5, 3),
    "Santa Inês": (6, 3),
    "Centro Histórico": (5, 3),
    "Timon": (4, 2),
    "Grajaú": (3, 2),
    "Maracanã": (4, 2),
    "São José de Ribamar": (4, 2),
    "Bacabal": (4, 2),
    "Zé Doca": (2, 1),
    "São João dos Patos": (2, 0),
}

# Normaliza o campo "campus" da planilha de PI (grafias e siglas variadas).
ALIASES = {
    "monte castelo": "Monte Castelo",
    "imperatriz": "Imperatriz",
    "açailândia": "Açailândia",
    "aca": "Açailândia",
    "araioses": "Araioses",
    "caxias": "Caxias",
    "codó": "Codó",
    "timon": "Timon",
    "grajaú": "Grajaú",
    "gra": "Grajaú",
    "centro histórico": "Centro Histórico",
    "são josé de ribamar": "São José de Ribamar",
    "maracanã": "Maracanã",
    "são joão dos patos": "São João dos Patos",
    "zdc": "Zé Doca",
}

TIPOS_PATENTE = {"Patente de Invenção", "Modelo de Utilidade"}


def _contagens_pi():
    software, patentes = Counter(), Counter()
    for campus, tipo in RegistroPI.objects.values_list("campus", "tipo"):
        nome = ALIASES.get(campus.strip().lower())
        if not nome:
            continue
        if tipo == "Software":
            software[nome] += 1
        elif tipo in TIPOS_PATENTE:
            patentes[nome] += 1
    return software, patentes


def _selo_por_indice(indice):
    for selo in SELOS[1:]:
        if indice >= selo["minimo"]:
            return selo
    return None


def _visitas_realizadas():
    return dict(
        Visita.objects.filter(status=Visita.Status.REALIZADA)
        .values_list("campus__nome")
        .annotate(n=Count("id"))
    )


def certificacao_campi():
    software, patentes = _contagens_pi()
    visitas_por_campus = _visitas_realizadas()

    campi = []
    for nome, (projetos, parcerias) in SIMULADOS.items():
        valores = {
            "visitas": visitas_por_campus.get(nome, 0),
            "projetos": projetos,
            "parcerias": parcerias,
            "software": software[nome],
            "patentes": patentes[nome],
        }
        indicadores = []
        indice = 0.0
        for ind in INDICADORES:
            valor = valores[ind["chave"]]
            alcance = min(valor / ind["meta"], 1)
            pontos = alcance * ind["peso"]
            indice += pontos
            indicadores.append({
                **ind,
                "valor": valor,
                "alcance": round(alcance * 100),
                "pontos": round(pontos, 1),
            })
        campi.append({
            "nome": nome,
            "indicadores": indicadores,
            "indice": round(indice, 1),
            "selo": _selo_por_indice(indice),
        })

    campi.sort(key=lambda c: -c["indice"])

    diamante = SELOS[0]
    if campi and campi[0]["indice"] >= diamante["minimo"]:
        campi[0]["selo"] = diamante

    for posicao, campus in enumerate(campi, start=1):
        campus["posicao"] = posicao

    distribuicao = []
    for selo in SELOS:
        distribuicao.append({**selo, "total": sum(1 for c in campi if c["selo"] and c["selo"]["chave"] == selo["chave"])})
    sem_selo = sum(1 for c in campi if not c["selo"])

    return {
        "indicadores": INDICADORES,
        "selos": SELOS,
        "campi": campi,
        "destaque": campi[0] if campi and campi[0]["selo"] == diamante else None,
        "distribuicao": distribuicao,
        "sem_selo": sem_selo,
        "total_campi": len(campi),
    }
