import os
import io
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from .doc_alias import ALIAS_DOCUMENTOS

FOLDER_PADRE_ID = "1s_MMJ4iLJlnUVUXrUjq6Yzznpx0SUoEG"
SCOPES = ["https://www.googleapis.com/auth/drive"]

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CREDENTIALS_FILE = os.path.join(
    BASE_DIR,
    "services",
    "Cliente-GyT-Ficsa-AE.json"
)

TOKEN_FILE = os.path.join(
    BASE_DIR,
    "services",
    "token.json"
)


def get_drive_service():
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE,
            SCOPES
        )
        creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build("drive", "v3", credentials=creds)


def crear_carpeta_drive(codigo_expediente):
    service = get_drive_service()

    metadata = {
        "name": f"{codigo_expediente}",
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [FOLDER_PADRE_ID],
    }

    carpeta = service.files().create(
        body=metadata,
        fields="id"
    ).execute()

    return carpeta["id"]


def subir_archivo_drive(archivo, carpeta_id, codigo_expediente, codigo_documento):
    service = get_drive_service()

    extension = os.path.splitext(archivo.name)[1]

    alias = ALIAS_DOCUMENTOS.get(codigo_documento, "DOCUMENTO")

    nombre_final = (
        f"{codigo_expediente}_"
        f"{codigo_documento}_"
        f"{alias}"
        f"{extension}"
        )

    media = MediaIoBaseUpload(
        io.BytesIO(archivo.read()),
        mimetype=archivo.content_type,
        resumable=True,
    )

    metadata = {
        "name": nombre_final,
        "parents": [carpeta_id],
    }

    file = service.files().create(
        body=metadata,
        media_body=media,
        fields="id, webViewLink",
    ).execute()

    return file["webViewLink"]
