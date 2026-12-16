from django.contrib import admin

from .models import Campus, Disponibilidade, GestorInovacao, Visita


class GestorInline(admin.TabularInline):
    model = GestorInovacao
    extra = 0
    fields = ("nome", "funcao", "email", "telefone", "ato_designacao", "ativo")


@admin.register(Campus)
class CampusAdmin(admin.ModelAdmin):
    list_display = ("nome", "ativo")
    list_filter = ("ativo",)
    search_fields = ("nome",)
    inlines = [GestorInline]


@admin.register(GestorInovacao)
class GestorInovacaoAdmin(admin.ModelAdmin):
    list_display = ("nome", "campus", "funcao", "email", "telefone", "ativo")
    list_filter = ("ativo", "funcao", "campus")
    search_fields = ("nome", "email", "lotacao", "ato_designacao")


@admin.register(Visita)
class VisitaAdmin(admin.ModelAdmin):
    list_display = ("data", "campus", "organizacao", "setor", "municipio", "status")
    list_filter = ("status", "setor", "campus")
    search_fields = ("organizacao", "municipio", "objetivo", "responsavel")
    date_hierarchy = "data"


@admin.register(Disponibilidade)
class DisponibilidadeAdmin(admin.ModelAdmin):
    list_display = ("data", "hora_inicio", "hora_fim", "campus", "local", "vagas")
    list_filter = ("campus",)
    search_fields = ("local", "temas", "responsavel")
    date_hierarchy = "data"
