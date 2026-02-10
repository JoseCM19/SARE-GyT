import uuid
from django.db import models


class Usuario(models.Model):

    ROL_CHOICES = [
        ("ESTUDIANTE", "Estudiante"),
        ("REVISOR", "Revisor"),
        ("ADMIN", "Administrador"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    nombre = models.CharField(max_length=255)
    rol = models.CharField(max_length=20, choices=ROL_CHOICES)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "usuario"

    def __str__(self):
        return f"{self.nombre} ({self.rol})"


class Expediente(models.Model):

    TIPO_CHOICES = [
        ("BACHILLER", "Bachiller"),
        ("TITULO", "Título"),
    ]

    ESTADO_CHOICES = [
        ("PENDIENTE", "Pendiente"),
        ("OBSERVADO", "Observado"),
        ("REENVIADO", "Reenviado"),
        ("APROBADO", "Aprobado"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    codigo_temporal = models.CharField(max_length=30, unique=True)
    codigo_oficial = models.CharField(max_length=30, unique=True, null=True, blank=True)

    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    nombres_completos = models.CharField(max_length=255)
    correo_estudiante = models.EmailField()
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES)

    carpeta_drive_id = models.CharField(max_length=255)

    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_ultima_modificacion = models.DateTimeField(auto_now=True)
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)

    iteraciones = models.PositiveIntegerField(default=0)

    revisor_asignado = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="expedientes_asignados"
    )

    class Meta:
        managed = False
        db_table = "expediente"

    def __str__(self):
        return self.codigo_temporal


class Documento(models.Model):

    ESTADO_DOCUMENTO_CHOICES = [
        ("SIN_REVISAR", "Sin revisar"),
        ("APROBADO", "Aprobado"),
        ("OBSERVADO", "Observado"),
        ("REENVIADO", "Reenviado"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expediente = models.ForeignKey(
        Expediente,
        on_delete=models.CASCADE,
        related_name="documentos"
    )

    codigo_documento = models.CharField(max_length=10)
    nombre_documento = models.CharField(max_length=255)
    obligatorio = models.BooleanField(default=True)

    link_drive = models.URLField(max_length=500)
    estado_documento = models.CharField(max_length=20, choices=ESTADO_DOCUMENTO_CHOICES)

    observacion_actual = models.TextField(null=True, blank=True)

    fecha_subida = models.DateTimeField(auto_now_add=True)
    fecha_ultima_revision = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "documento"
        unique_together = ("expediente", "codigo_documento")

    def __str__(self):
        return f"{self.codigo_documento} - {self.nombre_documento}"


class Revision(models.Model):

    ESTADO_REVISION_CHOICES = [
        ("APROBADO", "Aprobado"),
        ("OBSERVADO", "Observado"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    expediente = models.ForeignKey(
        Expediente,
        on_delete=models.CASCADE,
        related_name="revisiones"
    )

    documento = models.ForeignKey(
        Documento,
        on_delete=models.CASCADE,
        related_name="revisiones"
    )

    revisor = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="revisiones_realizadas"
    )

    estado_asignado = models.CharField(max_length=20, choices=ESTADO_REVISION_CHOICES)
    observacion = models.TextField(null=True, blank=True)
    iteracion = models.PositiveIntegerField()
    fecha_revision = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "revision"

    def __str__(self):
        return f"Rev {self.iteracion} - {self.estado_asignado}"


class TokenAcceso(models.Model):

    TIPO_TOKEN_CHOICES = [
        ("REVISION", "Revisión"),
        ("CORRECCION", "Corrección"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expediente = models.ForeignKey(
        Expediente,
        on_delete=models.CASCADE,
        related_name="tokens"
    )

    token_hash = models.CharField(max_length=128, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPO_TOKEN_CHOICES)

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField()

    usado = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = "token_acceso"

    def __str__(self):
        return f"{self.tipo} - {self.expediente.codigo_temporal}"


class CorrelativoAnual(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    anio = models.PositiveIntegerField()
    facultad = models.CharField(max_length=20)
    ultimo_numero = models.PositiveIntegerField(default=0)

    class Meta:
        managed = False
        db_table = "correlativo_anual"
        unique_together = ("anio", "facultad")

    def __str__(self):
        return f"{self.facultad} - {self.anio}"
