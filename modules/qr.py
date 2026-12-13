import io
import qrcode
from qrcode.constants import ERROR_CORRECT_M


MAX_CARACTERES = 500

def generar_qr(texto: str):

    """Genera un código QR y lo devulve como imagen PNG en memoria."""

    qr = qrcode.QRcode(
        version=None,              # Tamaño automático según el contenido
        error_correction=ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(texto)
    qr.make(fit=True)

    imagen = qr.make_image(fill_color="Black", back_color="white")

    buffer = io.BytesIO()
    imagen.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer
