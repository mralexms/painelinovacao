from django.db import migrations

# Lista inicial dos campi do IFMA; pode ser corrigida no admin (Campi).
CAMPI = [
    "Açailândia", "Alcântara", "Araioses", "Bacabal", "Barra do Corda",
    "Barreirinhas", "Buriticupu", "Carolina", "Caxias", "Centro Histórico",
    "Codó", "Coelho Neto", "Grajaú", "Imperatriz", "Itapecuru-Mirim",
    "Maracanã", "Monte Castelo", "Pedreiras", "Pinheiro", "Porto Franco",
    "Presidente Dutra", "Rosário", "Santa Inês", "São João dos Patos",
    "São José de Ribamar", "São Raimundo das Mangabeiras", "Timon", "Viana",
    "Zé Doca",
]


def criar(apps, schema_editor):
    Campus = apps.get_model("prospeccao", "Campus")
    for nome in CAMPI:
        Campus.objects.get_or_create(nome=nome)


class Migration(migrations.Migration):
    dependencies = [("prospeccao", "0001_initial")]
    operations = [migrations.RunPython(criar, migrations.RunPython.noop)]
