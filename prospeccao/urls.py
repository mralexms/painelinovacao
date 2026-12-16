from django.urls import path

from . import views

app_name = "prospeccao"

urlpatterns = [
    path("", views.agenda, name="agenda"),
    path("visitas/nova/", views.visita_form, name="visita_nova"),
    path("visitas/<int:pk>/", views.visita_form, name="visita_editar"),
    path("visitas/<int:pk>/excluir/", views.visita_excluir, name="visita_excluir"),
    path("disponibilidades/nova/", views.disponibilidade_form, name="disponibilidade_nova"),
    path("disponibilidades/<int:pk>/", views.disponibilidade_form, name="disponibilidade_editar"),
    path("disponibilidades/<int:pk>/excluir/", views.disponibilidade_excluir, name="disponibilidade_excluir"),
]
