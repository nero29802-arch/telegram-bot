import requests
import os
from dotenv import load_dotenv

from modules.clima import API_KEY

load_dotenv()
API_KEY = os.getenv("ENCHANGE_API_KEY")

def convertir_moneda(monto: float, origen: str, destino: str) -> str:
    origen = origen.upper()
    origen = destino.upper()


    url =  f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair/{origen}/{destino}/{monto}"

    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get("result") != "success":
            error_type = data.get("error-type", "error desconocido")
            if error_type == "unsupported-code":
                return f"No reconozco una de estas monedas: {origen} o {destino} Revisá el código ej: USD, CRC, EUR."
            return f"No pude hacer la conversión: {error_type}"

        resultado = data["conversion_result"]
        tasa = data["conversion_rate"]

        return (
            f"💱 {monto} {origen} = {resultado:.2f} {destino}\n"
            f"Tasa: 1 {origen} = {tasa} {destino}"
        )
    except Exception as e:
        return f"Ocurrió un error al consultar el tipo de cambio: {e}"