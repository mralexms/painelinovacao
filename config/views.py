from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.shortcuts import render

from prospeccao.models import Campus, GestorInovacao

from .certificacao import certificacao_campi
from .projetos_mock import dashboard_projetos


@login_required
def home(request):
    return render(request, "home.html", {"cert": certificacao_campi()})


@login_required
def estrategia(request):
    return render(request, "estrategia.html")


@login_required
def projetos(request):
    return render(request, "projetos.html", {"dash": dashboard_projetos()})


@login_required
def atores(request):
    campi = list(
        Campus.objects.filter(ativo=True).prefetch_related(
            Prefetch(
                "gestores",
                # "-funcao": titular antes de substituto
                queryset=GestorInovacao.objects.filter(ativo=True).order_by("-funcao", "nome"),
                to_attr="gestores_ativos",
            )
        )
    )
    com_gestor = [c for c in campi if c.gestores_ativos]
    sem_gestor = [c for c in campi if not c.gestores_ativos]
    return render(
        request,
        "atores.html",
        {
            "campi_com_gestor": com_gestor,
            "campi_sem_gestor": sem_gestor,
            "total_campi": len(campi),
            "cobertura": round(100 * len(com_gestor) / len(campi)) if campi else 0,
        },
    )


DELIVERABLES = [
    {"numero": "01", "titulo": "Mapa de Competências", "descricao": "Pessoas, grupos, laboratórios, projetos e serviços."},
    {"numero": "02", "titulo": "Mapa do Território", "descricao": "Atores, vocações, cadeias e desafios prioritários."},
    {"numero": "03", "titulo": "Matriz de Oportunidades", "descricao": "Cruzamento entre capacidades, problemas e parceiros."},
    {"numero": "04", "titulo": "Agenda Prioritária", "descricao": "Seleção justificada de atores e oportunidades."},
    {"numero": "05", "titulo": "Plano de Aproximação", "descricao": "Responsáveis, mensagens, materiais e objetivos."},
    {"numero": "06", "titulo": "Cronograma de Prospecção", "descricao": "Visitas, objetivos, prazos e resultados esperados."},
    {"numero": "07", "titulo": "Ficha de Demanda", "descricao": "Problema, parceiro, evidências e encaminhamentos."},
    {"numero": "08", "titulo": "Carteira Inicial de Projetos", "descricao": "Setor produtivo, poder público e impacto socioambiental."},
    {"numero": "09", "titulo": "Painel de Indicadores", "descricao": "Capacidade, execução, resultados e impactos."},
]


@login_required
def entregaveis(request):
    return render(request, "entregaveis.html", {"deliverables": DELIVERABLES})


OBSERVATORIO_LEVELS = [
    {"numero": 1, "letra": "C", "titulo": "Capacidade", "descricao": "Estrutura disponível para inovar.", "itens": ["Competências mapeadas", "Laboratórios aptos", "Equipes mobilizadas"]},
    {"numero": 2, "letra": "A", "titulo": "Articulação", "descricao": "Conexões efetivas com o território.", "itens": ["Atores mapeados", "Visitas realizadas", "Redes integradas"]},
    {"numero": 3, "letra": "D", "titulo": "Demanda", "descricao": "Problemas identificados e qualificados.", "itens": ["Desafios registrados", "Municípios alcançados", "Demandas priorizadas"]},
    {"numero": 4, "letra": "E", "titulo": "Execução", "descricao": "Conversão das demandas em ação.", "itens": ["Propostas elaboradas", "Parcerias formalizadas", "Recursos mobilizados"]},
    {"numero": 5, "letra": "R", "titulo": "Resultados", "descricao": "Produtos e mudanças imediatamente observáveis.", "itens": ["Soluções entregues", "Tecnologias transferidas", "Empreendimentos apoiados"]},
    {"numero": 6, "letra": "I", "titulo": "Impacto", "descricao": "Transformações territoriais sustentadas.", "itens": ["Talentos retidos", "Serviços públicos aprimorados", "Impacto econômico e social"]},
]


@login_required
def observatorio_territorial(request):
    return render(
        request,
        "observatorio_territorial.html",
        {"levels": OBSERVATORIO_LEVELS},
    )


@login_required
def observatorio(request):
    return render(request, "observatorio.html")
