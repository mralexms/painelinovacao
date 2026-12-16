from django.conf import settings
from django.db import models


class Campus(models.Model):
    nome = models.CharField(max_length=80, unique=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]
        verbose_name_plural = "Campi"

    def __str__(self):
        return self.nome


class GestorInovacao(models.Model):
    """Servidor designado como gestor de inovação de um campus."""

    class Funcao(models.TextChoices):
        TITULAR = "titular", "Titular"
        SUBSTITUTO = "substituto", "Substituto(a)"

    campus = models.ForeignKey(Campus, on_delete=models.PROTECT, related_name="gestores")
    nome = models.CharField(max_length=160)
    funcao = models.CharField("função", max_length=12, choices=Funcao.choices, default=Funcao.TITULAR)
    lotacao = models.CharField(
        "lotação", max_length=160, blank=True,
        help_text="Setor ou departamento do servidor no campus.",
    )
    email = models.EmailField("e-mail", blank=True)
    telefone = models.CharField(max_length=40, blank=True)
    ato_designacao = models.CharField(
        "ato de designação", max_length=120, blank=True,
        help_text="Portaria ou outro ato que designou o gestor.",
    )
    inicio = models.DateField("início da gestão", null=True, blank=True)
    ativo = models.BooleanField(
        default=True, help_text="Desmarque quando o servidor deixar a função."
    )
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["campus__nome", "-funcao", "nome"]
        verbose_name = "gestor de inovação"
        verbose_name_plural = "gestores de inovação"

    def __str__(self):
        return f"{self.nome} ({self.campus}, {self.get_funcao_display()})"


class Registro(models.Model):
    """Campos comuns às visitas e às disponibilidades."""

    campus = models.ForeignKey(Campus, on_delete=models.PROTECT)
    responsavel = models.CharField("responsável", max_length=120)
    contato = models.CharField(
        max_length=120, blank=True, help_text="E-mail ou telefone do responsável."
    )
    criado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+", editable=False,
    )
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Visita(Registro):
    """Visita de um campus a uma empresa ou organização (prospecção ativa)."""

    class Status(models.TextChoices):
        PLANEJADA = "planejada", "Planejada"
        REALIZADA = "realizada", "Realizada"
        CANCELADA = "cancelada", "Cancelada"

    class Setor(models.TextChoices):
        INDUSTRIA = "industria", "Indústria"
        AGRO = "agro", "Agropecuária e agroindústria"
        COMERCIO = "comercio", "Comércio e serviços"
        TECNOLOGIA = "tecnologia", "Tecnologia"
        PUBLICO = "publico", "Poder público"
        TERCEIRO = "terceiro", "Terceiro setor e cooperativas"
        OUTRO = "outro", "Outro"

    organizacao = models.CharField("empresa ou organização", max_length=200)
    setor = models.CharField(max_length=20, choices=Setor.choices)
    municipio = models.CharField("município", max_length=80)
    data = models.DateField()
    hora = models.TimeField(null=True, blank=True)
    objetivo = models.TextField(help_text="O que se pretende com a visita.")
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PLANEJADA
    )
    resultado = models.TextField(
        blank=True,
        help_text="Depois da visita: demandas identificadas e próximos passos.",
    )

    class Meta:
        ordering = ["data", "hora"]
        verbose_name = "visita a empresa"
        verbose_name_plural = "visitas a empresas"

    def __str__(self):
        return f"{self.campus} → {self.organizacao} ({self.data:%d/%m/%Y})"


class Disponibilidade(Registro):
    """Horário em que o campus pode receber visitas de possíveis parceiros."""

    data = models.DateField()
    hora_inicio = models.TimeField("início")
    hora_fim = models.TimeField("fim")
    local = models.CharField(
        max_length=160, help_text="Laboratório, núcleo ou espaço que receberá a visita."
    )
    temas = models.TextField(
        "o que pode ser apresentado",
        help_text="Competências, laboratórios, serviços ou projetos que o parceiro poderá conhecer.",
    )
    vagas = models.PositiveSmallIntegerField(
        default=1, help_text="Quantas visitas podem ser recebidas nesse horário."
    )

    class Meta:
        ordering = ["data", "hora_inicio"]
        verbose_name = "disponibilidade para receber visitas"
        verbose_name_plural = "disponibilidades para receber visitas"

    def __str__(self):
        return f"{self.campus} · {self.data:%d/%m/%Y} {self.hora_inicio:%H:%M}"
