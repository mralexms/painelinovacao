from django.urls import path

from . import views_gestores

app_name = "gestores"

urlpatterns = [
    path("novo/", views_gestores.gestor_form, name="novo"),
    path("<int:pk>/", views_gestores.gestor_form, name="editar"),
]
