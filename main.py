import os
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

from modules.moneda import convertir_moneda
from modules.noticias import obtener_noticias
from datetime import datetime
from modules.clima import obtener_clima
from modules.qr import generar_qr, MAX_CARACTERES
from modules.recordatorios import (
    programar_recordatorio,
    inicializar_db,
    restaurar_recordatorios_pendientes,
obtener_pendientes_por_chat,
cancelar_recordatorio,
)

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")


# --- Comandos ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "¡Hola! Soy tu bot Zeuscito 🤖\n\n"
        "Comandos disponibles:\n"
        "/clima <ciudad> - Consulta el clima\n"
        "/recordar <minutos> <mensaje> - Te aviso en X minutos"
        "/misrecordatorios - Lista tus recordatorios pendientes\n"
        "/cancelar <ID> - Cancelar un recordatorio\n"
        "/noticias <categoria> - Titulares (businnes, entertaiment,"
        "general, health, science, sports, technologies)\n"
        "/moneda <monto> <origen> <destino> - Convierte entre monedas"
        "/qr <texto o link> - Genera un Código QR"
    )


async def clima(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /clima <ciudad>\nEj: /clima San José")
        return

    ciudad = " ".join(context.args)
    await update.message.reply_text("Consultando... 🔎")
    resultado = obtener_clima(ciudad)
    await update.message.reply_text(resultado)


async def recordar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text(
            "Uso: /recordar <minutos> <mensaje>\nEj: /recordar 10 Sacar la comida del horno"
        )
        return

    try:
        minutos = int(context.args[0])
    except ValueError:
        await update.message.reply_text("El primer valor debe ser un número de minutos.")
        return

    mensaje = " ".join(context.args[1:])
    chat_id = update.effective_chat.id

    await update.message.reply_text(
        f" Listo, te recuerdo en {minutos} minuto(s): \"{mensaje}\""
    )

    # Se programa en segundo plano, sin bloquear el bot
    asyncio.create_task(
        programar_recordatorio(context, chat_id, mensaje, minutos)
    )

async def misrecordatorios(update: Update, context: ContextTypes.DEFAULT_TYPE):

    chat_id = update.effective_chat.id
    pendientes = obtener_pendientes_por_chat(chat_id)


    if not pendientes:
        await update.message.reply_text("No tenés recordatorios pendientes 📭")
        return

    lineas = ["Tus recordatorios pendientes:\n"]
    for id_rec, mensaje, fecha_str in pendientes:
        fecha = datetime.fromisoformat(fecha_str)
        lineas.append(f"🔹 ID {id_rec}: \"{mensaje}\" — {fecha.strftime('%d/%m %H:%M')}")


    lineas.append("\nUsá /cancelar <ID> para cancelar uno.")
    await update.message.reply_text("\n".join(lineas))

async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Uso: /cancelar <ID>\nMirá los IDs con misrecordatorios"
        )
        return

    try:
        id_recordatorio = int(context.args[0])
    except ValueError:
        await update.message.reply_text("El ID debe ser en número.")
        return

    chat_id = update.effective_chat.id

    if cancelar_recordatorio(id_recordatorio, chat_id):
        await update.message.reply_text(
            "No encontré ese recordatorio por favor revisá el ID con /misrecordatorios."
        )


async def noticias(update: Update, context: ContextTypes.DEFAULT_TYPE):
    categoria = context.args[0] if context.args else "general"

    await update.message.reply_text("Buscando noticias... 🔎")
    resultado = obtener_noticias(categoria)
    await update.message.reply_text(resultado)


async def moneda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 3:
        await update.message.reply_text(
            "Uso: /moneda <monto> <origen> <destino\n"
            "Ej: /moneda 100 USD CRC"

        )
        return

    try:
        monto = float(context.args[0])
    except ValueError:
        await update.message.reply_text("El monto debe ser un número. Ej: /moneda 100 USD CRC")
        return

    origen = context.args[1]
    destino = context.args[2]


    await update.message.reply_text("Consultando tipo de cambio... 💱")
    resultado = convertir_moneda(monto, origen, destino)
    await update.message.reply_text(resultado)



async def qr_comando(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Uso: /qr <texto o link>\n"
            "Ej: /qr https://githun.com/nero29802-arch"
        )
        return

    texto = " ".join(context.args)

    if len(texto) > MAX_CARACTERES:
        await update.message.reply_text(
            f"El texto es muy largo (máximo {MAX_CARACTERES} caracteres."
        )
        return

    try:
        imagen = generar_qr(texto)
        await update.message.reply_text(
            photo=imagen,
            caption=f" QR generado para:\n{texto}"
        )
    except Exception as e:
        await update.message.reply_text(f"No pude gerenar el QR {e}")


# --- Main ---

def main():
    inicializar_db()

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clima", clima))
    app.add_handler(CommandHandler("recordar", recordar))
    app.add_handler(CommandHandler("misrecordatorios", misrecordatorios))
    app.add_handler(CommandHandler("cancelar", cancelar))
    app.add_handler(CommandHandler("noticias", noticias))
    app.add_handler(CommandHandler("moneda", moneda))
    app.add_handler(CommandHandler("qr, qr_comando"))


    app.job_queue.run_once(
        lambda ctx:asyncio.create_task(restaurar_recordatorios_pendientes(app)),
        when=1
    )

    print("Bot corriendo... presioná Ctrl+C para detener.")
    app.run_polling(stop_signals=None)


if __name__ == "__main__":
    main()