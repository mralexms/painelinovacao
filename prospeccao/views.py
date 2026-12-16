import calendar
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import DisponibilidadeForm, VisitaForm
from .models import Campus, Disponibilidade, Visita

MESES = [
    "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
    "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]


def _mes(valor, hoje):
    try:
        ano, mes = (int(p) for p in valor.split("-"))
        return date(ano, mes, 1)
    except (AttributeError, ValueError):
        return hoje.replace(day=1)


def _vizinho(mes, delta):
    indice = mes.year * 12 + mes.month - 1 + delta
    return date(indice // 12, indice % 12 + 1, 1)


@login_required
def agenda(request):
    hoje = timezone.localdate()
    mes = _mes(request.GET.get("mes"), hoje)
    campi = Campus.objects.filter(ativo=True)
    campus = campi.filter(pk=request.GET.get("campus") or None).first()

    visitas = Visita.objects.select_related("campus")
    disponibilidades = Disponibilidade.objects.select_related("campus")
    if campus:
        visitas = visitas.filter(campus=campus)
        disponibilidades = disponibilidades.filter(campus=campus)

    semanas_datas = calendar.Calendar(firstweekday=6).monthdatescalendar(mes.year, mes.month)
    inicio, fim = semanas_datas[0][0], semanas_datas[-1][-1]
    por_dia = {}
    for v in visitas.filter(data__range=(inicio, fim)):
        por_dia.setdefault(v.data, []).append({"tipo": "visita", "obj": v})
    for d in disponibilidades.filter(data__range=(inicio, fim)):
        por_dia.setdefault(d.data, []).append({"tipo": "disponibilidade", "obj": d})
    semanas = [
        [
            {
                "data": dia,
                "fora": dia.month != mes.month,
                "hoje": dia == hoje,
                "eventos": por_dia.get(dia, []),
            }
            for dia in semana
        ]
        for semana in semanas_datas
    ]

    filtro = f"&campus={campus.pk}" if campus else ""
    context = {
        "campi": campi,
        "campus": campus,
        "mes_nome": f"{MESES[mes.month]} de {mes.year}",
        "mes_anterior": f"?mes={_vizinho(mes, -1):%Y-%m}{filtro}",
        "mes_seguinte": f"?mes={_vizinho(mes, 1):%Y-%m}{filtro}",
        "mes_atual": f"?mes={hoje:%Y-%m}{filtro}",
        "mes_param": f"{mes:%Y-%m}",
        "semanas": semanas,
        "dias_semana": ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"],
        "proximas_visitas": visitas.filter(data__gte=hoje, status=Visita.Status.PLANEJADA)[:8],
        "visitas_realizadas": visitas.filter(status=Visita.Status.REALIZADA).order_by("-data")[:5],
        "disponibilidades": disponibilidades.filter(data__gte=hoje)[:8],
        "kpis": {
            "planejadas": visitas.filter(data__gte=hoje, status=Visita.Status.PLANEJADA).count(),
            "realizadas": visitas.filter(status=Visita.Status.REALIZADA).count(),
            "disponibilidades": disponibilidades.filter(data__gte=hoje).count(),
            "campi_ativos": len(
                set(visitas.values_list("campus", flat=True))
                | set(disponibilidades.values_list("campus", flat=True))
            ),
        },
    }
    return render(request, "prospeccao/agenda.html", context)


def _formulario(request, modelo, form_class, pk, titulo, template_ctx):
    obj = get_object_or_404(modelo, pk=pk) if pk else None
    if request.method == "POST":
        form = form_class(request.POST, instance=obj)
        if form.is_valid():
            registro = form.save(commit=False)
            if not registro.pk:
                registro.criado_por = request.user
            registro.save()
            request.session["prospeccao_campus"] = registro.campus_id
            messages.success(request, "Registro salvo na agenda.")
            return redirect(f"{reverse('prospeccao:agenda')}?mes={registro.data:%Y-%m}")
    else:
        inicial = {}
        if not obj:
            inicial["campus"] = request.GET.get("campus") or request.session.get("prospeccao_campus")
            if request.GET.get("data"):
                inicial["data"] = request.GET["data"]
        form = form_class(instance=obj, initial=inicial)
    return render(
        request,
        "prospeccao/form.html",
        {"form": form, "obj": obj, "titulo": titulo, **template_ctx},
    )


@login_required
def visita_form(request, pk=None):
    return _formulario(
        request, Visita, VisitaForm, pk,
        "Editar visita" if pk else "Nova visita a empresa",
        {
            "tipo": "visita",
            "descricao": "Registre a visita que o campus fará a uma empresa ou organização. Depois da visita, volte aqui para marcar como realizada e contar o resultado.",
            "excluir_url": reverse("prospeccao:visita_excluir", args=[pk]) if pk else None,
        },
    )


@login_required
def disponibilidade_form(request, pk=None):
    return _formulario(
        request, Disponibilidade, DisponibilidadeForm, pk,
        "Editar disponibilidade" if pk else "Nova disponibilidade",
        {
            "tipo": "disponibilidade",
            "descricao": "Informe um horário em que o campus pode receber empresas e possíveis parceiros, e o que eles poderão conhecer.",
            "excluir_url": reverse("prospeccao:disponibilidade_excluir", args=[pk]) if pk else None,
        },
    )


def _excluir(request, modelo, pk):
    obj = get_object_or_404(modelo, pk=pk)
    mes = f"{obj.data:%Y-%m}"
    obj.delete()
    messages.success(request, "Registro excluído da agenda.")
    return redirect(f"{reverse('prospeccao:agenda')}?mes={mes}")


@login_required
@require_POST
def visita_excluir(request, pk):
    return _excluir(request, Visita, pk)


@login_required
@require_POST
def disponibilidade_excluir(request, pk):
    return _excluir(request, Disponibilidade, pk)
