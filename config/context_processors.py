NAV_ITEMS = [
    {"label": "Visão geral", "url_name": "home", "icon": "visao"},
    {"label": "Eixos estratégicos", "url_name": "eixos:list", "icon": "eixos"},
    {"label": "Planos de ação", "url_name": "planos_de_acao:list", "icon": "planos"},
    {"label": "Projetos", "url_name": "projetos", "icon": "projetos"},
    {"label": "Atores e governança", "url_name": "atores", "icon": "atores", "namespace": "gestores"},
    {"label": "Agenda de prospecção", "url_name": "prospeccao:agenda", "icon": "agenda", "namespace": "prospeccao"},
    {"label": "Mapa de Competências", "url_name": "observatorio", "icon": "competencias"},
    {"label": "Propriedade Intelectual", "url_name": "propriedade_intelectual:dashboard", "icon": "pi"},
]


def navigation(request):
    return {"nav_items": NAV_ITEMS}
