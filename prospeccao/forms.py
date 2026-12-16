from django import forms

from .models import Campus, Disponibilidade, GestorInovacao, Visita

CAMPO = (
    "mt-1 block w-full rounded-[10px] border border-[#c9d0c8] bg-white px-3 py-2.5 "
    "text-sm text-ifma-navy focus:border-ifma-green focus:outline-none "
    "focus:ring-2 focus:ring-ifma-green/20"
)
CAIXA = "mt-2 h-4 w-4 accent-[#1e7f45]"


class EstiloMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "campus" in self.fields:
            self.fields["campus"].queryset = Campus.objects.filter(ativo=True)
            self.fields["campus"].empty_label = "Selecione o campus"
        for field in self.fields.values():
            caixa = isinstance(field.widget, forms.CheckboxInput)
            field.widget.attrs.setdefault("class", CAIXA if caixa else CAMPO)


class GestorForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = GestorInovacao
        fields = [
            "campus", "nome", "funcao", "lotacao", "email", "telefone",
            "ato_designacao", "inicio", "ativo",
        ]
        widgets = {
            "inicio": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def clean(self):
        dados = super().clean()
        campus, funcao = dados.get("campus"), dados.get("funcao")
        if dados.get("ativo") and campus and funcao == GestorInovacao.Funcao.TITULAR:
            outros = GestorInovacao.objects.filter(
                campus=campus, funcao=funcao, ativo=True
            ).exclude(pk=self.instance.pk)
            if outros.exists():
                self.add_error(
                    "funcao",
                    f"{campus} já tem gestor titular ativo ({outros.first().nome}). "
                    "Desative o anterior ou cadastre este como substituto.",
                )
        return dados


class VisitaForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Visita
        fields = [
            "campus", "organizacao", "setor", "municipio", "data", "hora",
            "objetivo", "responsavel", "contato", "status", "resultado",
        ]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "hora": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "objetivo": forms.Textarea(attrs={"rows": 3}),
            "resultado": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        dados = super().clean()
        if dados.get("status") == Visita.Status.REALIZADA and not dados.get("resultado"):
            self.add_error("resultado", "Conte o resultado da visita realizada.")
        return dados


class DisponibilidadeForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Disponibilidade
        fields = [
            "campus", "data", "hora_inicio", "hora_fim", "local", "vagas",
            "temas", "responsavel", "contato",
        ]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "hora_inicio": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "hora_fim": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "temas": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        dados = super().clean()
        inicio, fim = dados.get("hora_inicio"), dados.get("hora_fim")
        if inicio and fim and fim <= inicio:
            self.add_error("hora_fim", "O fim deve ser depois do início.")
        return dados
