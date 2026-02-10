import uuid

def generar_codigo_temporal():
    return f"EXP-{uuid.uuid4().hex[:6].upper()}"
