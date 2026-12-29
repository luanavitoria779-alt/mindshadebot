import os

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


def obter_chat_id_grupo():
    """Lê o ID do grupo configurado no Render."""
    valor = os.getenv("ANONIMO_CHAT_ID", "").strip()
    if not valor:
        return None

    try:
        return int(valor)
    except ValueError:
        return None


async def anonimo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia o envio de uma mensagem anônima pelo privado do bot."""
    if update.effective_chat.type != "private":
        await update.effective_message.reply_text(
            "🔒 Para enviar uma mensagem anônima, me chame no privado "
            "e use /anonimo."
        )
        return

    context.user_data["aguardando_mensagem_anonima"] = True
    await update.effective_message.reply_text(
        "🕶️ MODO ANÔNIMO\n\n"
        "Digite agora a mensagem que deseja publicar no grupo.\n"
        "Pode ser uma palavra, uma frase ou um texto completo.\n\n"
        "Quando você enviar, ela será publicada sem mostrar seu nome.\n\n"
        "Para desistir, use /cancelar_anonimo."
    )


async def cancelar_anonimo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela o envio anônimo em andamento."""
    context.user_data.pop("aguardando_mensagem_anonima", None)
    await update.effective_message.reply_text(
        "❌ Envio anônimo cancelado. Se quiser tentar novamente, use /anonimo."
    )


async def receber_mensagem_anonima(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Recebe o texto no privado e publica no grupo configurado."""
    if update.effective_chat.type != "private":
        return

    if not context.user_data.get("aguardando_mensagem_anonima"):
        return

    mensagem = (update.effective_message.text or "").strip()

    if not mensagem:
        await update.effective_message.reply_text(
            "Por enquanto, o modo anônimo aceita mensagens de texto. "
            "Digite uma palavra, frase ou texto, ou use /cancelar_anonimo."
        )
        return

    chat_id_grupo = obter_chat_id_grupo()

    if chat_id_grupo is None:
        await update.effective_message.reply_text(
            "⚠️ O grupo ainda não foi configurado no Render. "
            "Peça ao administrador para configurar a variável "
            "ANONIMO_CHAT_ID."
        )
        context.user_data.pop("aguardando_mensagem_anonima", None)
        return

    try:
        # Não usar Markdown/HTML aqui: o texto é escrito pelo usuário e pode
        # conter caracteres especiais que quebrariam a formatação.
        await context.bot.send_message(
            chat_id=chat_id_grupo,
            text=f"🕶️ MENSAGEM ANÔNIMA\n\n{mensagem}",
        )
    except Exception:
        await update.effective_message.reply_text(
            "⚠️ Não consegui publicar no grupo. Verifique se o bot está "
            "no grupo e se tem permissão para enviar mensagens."
        )
        context.user_data.pop("aguardando_mensagem_anonima", None)
        return

    context.user_data.pop("aguardando_mensagem_anonima", None)
    await update.effective_message.reply_text(
        "✅ Sua mensagem foi publicada anonimamente no grupo!"
    )


async def id_grupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostra o ID do grupo para configurar ANONIMO_CHAT_ID no Render."""
    if update.effective_chat.type not in ("group", "supergroup"):
        await update.effective_message.reply_text(
            "Use /idgrupo dentro do grupo para descobrir o ID dele."
        )
        return

    await update.effective_message.reply_text(
        f"ID deste grupo: {update.effective_chat.id}\n\n"
        "Copie esse número e cadastre no Render como variável "
        "ANONIMO_CHAT_ID."
    )


def registrar(app: Application):
    """Registra os comandos e o recebimento de mensagens privadas."""
    app.add_handler(CommandHandler("anonimo", anonimo))
    app.add_handler(CommandHandler("cancelar_anonimo", cancelar_anonimo))
    app.add_handler(CommandHandler("idgrupo", id_grupo))
    app.add_handler(
        MessageHandler(
            filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
            receber_mensagem_anonima,
        )
    )
