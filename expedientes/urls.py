from django.urls import path
from .views import registro_expediente, subir_documentos

urlpatterns = [
    path("", registro_expediente, name="registro_expediente"),
    path("subir/<uuid:expediente_id>/", subir_documentos, name="subir_documentos"),
]
