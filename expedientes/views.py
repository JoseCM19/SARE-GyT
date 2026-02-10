from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Expediente, Documento
from .services.codigo_service import generar_codigo_temporal
from .services.drive_service import crear_carpeta_drive, subir_archivo_drive
import re

DOCUMENTOS_BACHILLER = [
    ("05-B", "Formulario Único de Trámite SG - 002", True),
    ("06-B", "Documento Nacional de Identidad (DNI) VIGENTE, AMPLIADO AL 150%", True),
    ("07-B", "Constancia de Matrícula", True),
    ("08-B", "Constancia de Egreso", True),
    ("09-B", "Certificado de Estudios", True),
    ("10-B", "Plan de Estudios", True),
    ("11-B", "Constancia Curricular", True),
    ("12-B", "Constancia que acredite el desarrollo de un trabajo de investigación", False),
    ("13-B", "Certificado que acredite el conocimiento de un idioma extranjero, de preferencia inglés o lengua nativa", False),
    ("*-B", "Cuadro de Convalidaciones", False),
    ("14-B", "Constancia de no adeudo", True),
    ("15-B", "Voucher de pago por derecho de diploma", True),
    ("16-B", "Voucher de pago por certificación de diploma", True),
]

DOCUMENTOS_TITULO = [
    ("05-T", "Formulario Único de Trámite SG - 003", True),
    ("06-T", "Documento Nacional de Identidad (DNI) VIGENTE, AMPLIADO AL 150%", True),
    ("07-T", "Copia del Registro nacional de grados académicos y títulos profesionales", True),
    ("08-1-T", "Constancia de Matrícula", True),
    ("08-2-T", "Constancia de Egreso", True),
    ("09-T", "Constancia de depósito del documento en el repositorio, con su respectivo link permanente", True),
    ("10-T", "Constancia de verificación de originalidad del informe final", True),
    ("11-T", "Primera página del reporte automatizado de similitudes", True),
    ("12-T", "Recibo digital", True),
    ("13-T", "Copia del acta de la sustentación de tesis o trabajo de suficiencia profesional", True),
    ("14-T", "Voucher de pago por derecho de diploma", True),
    ("15-T", "Voucher de pago por certificación de diploma", True),
]

def limpiar_nombre(nombre):
    nombre = nombre.strip().upper()
    nombre = re.sub(r"[^A-Z0-9 ]", "", nombre)
    nombre = re.sub(r"\s+", "_", nombre)
    return nombre


@login_required
def registro_expediente(request):
    if request.method == "POST":
        tipo = request.POST["tipo"]
        nombres = request.POST["nombres_completos"]
        nombre_limpio = limpiar_nombre(nombres)
    
        codigo_temporal = generar_codigo_temporal()

        carpeta_id = crear_carpeta_drive(f"{codigo_temporal}-{nombre_limpio}")

        expediente = Expediente.objects.create(
            codigo_temporal=codigo_temporal,
            tipo=tipo,
            nombres_completos=nombres,
            correo_estudiante=request.user.email,
            estado="PENDIENTE",
            carpeta_drive_id=carpeta_id
        )

        docs = DOCUMENTOS_BACHILLER if tipo == "BACHILLER" else DOCUMENTOS_TITULO

        for codigo, nombre, obligatorio in docs:
            Documento.objects.create(
                expediente=expediente,
                codigo_documento=codigo,
                nombre_documento=nombre,
                obligatorio=obligatorio,
                estado_documento="SIN_REVISAR",
                link_drive=""
            )

        return redirect("subir_documentos", expediente.id)

    return render(request, "expedientes/registro.html")


@login_required
def subir_documentos(request, expediente_id):
    expediente = get_object_or_404(Expediente, id=expediente_id)
    documentos = expediente.documentos.all()

    if request.method == "POST":
        for doc in documentos:
            archivo = request.FILES.get(doc.codigo_documento)
            if archivo:
                link = subir_archivo_drive(
                    archivo, 
                    expediente.carpeta_drive_id, 
                    codigo_expediente=expediente.codigo_temporal,
                    codigo_documento=doc.codigo_documento
                    )
                doc.link_drive = link
                doc.save()

        return redirect("registro_expediente")

    return render(request, "expedientes/subir_documentos.html", {
        "expediente": expediente,
        "documentos": documentos
    })


