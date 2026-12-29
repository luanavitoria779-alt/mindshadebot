import os
import logging
import asyncio

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import vd
import adivinha
import emoji
import anonimo
import estado


# ============================================================
# CONFIGURAÇÕES DO RENDER
# ============================================================

TOKEN = os.getenv("BOT_TOKEN", "").strip()
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip()
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
PORT = int(os.getenv("PORT", "10000"))


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# ============================================================
# CONTROLE CENTRAL DOS JOGOS
# ============================================================

# Guarda qual jogo está ativo em cada grupo.
# Cada grupo pode ter seu próprio jogo.

JOGO_ATIVO = {}


def encerrar_jogos_dos_modulos(chat_id):
    """
    Encerra as partidas anteriores do grupo,
    sem apagar o histórico de desafios e temas usados.
    """

    # Encerra Verdade ou Desafio e cancela seu temporizador.
    vd.cancelar_partida(chat_id)

    # Encerra Adivinha.
    adivinha.encerrar_partida(chat_id)

    # Encerra Emoji.
    emoji.PARTIDAS.pop(chat_id, None)

    # Limpa o controle central.
    JOGO_ATIVO.pop(chat_id, None)


# ============================================================
# INICIAR OS JOGOS
# ============================================================

async def iniciar_vdd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    encerrar_jogos_dos_modulos(chat_id)

    await vd.vdd(update, context)

    partida = vd.PARTIDAS.get(chat_id)

    if partida and partida.get("ativa"):
        JOGO_ATIVO[chat_id] = "vdd"


async def iniciar_adivinha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    encerrar_jogos_dos_modulos(chat_id)

    await adivinha.adivinha(update, context)

    if chat_id in adivinha.PARTIDAS:
        JOGO_ATIVO[chat_id] = "adivinha"


async def iniciar_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    encerrar_jogos_dos_modulos(chat_id)

    await emoji.emoji(update, context)

    if chat_id in emoji.PARTIDAS:
        JOGO_ATIVO[chat_id] = "emoji"


# ============================================================
# COMANDO /DICA
# ============================================================

async def dica(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    jogo = JOGO_ATIVO.get(chat_id)

    if jogo == "adivinha" and chat_id in adivinha.PARTIDAS:
        await adivinha.dica(update, context)
        return

    if jogo == "emoji" and chat_id in emoji.PARTIDAS:
        await emoji.dica(update, context)
        return

    if jogo == "vdd":
        await update.effective_message.reply_text(
            "🎭 O Verdade ou Desafio não possui dicas. "
            "Escolha uma opção ou use /ok para continuar."
        )
        return

    JOGO_ATIVO.pop(chat_id, None)

    await update.effective_message.reply_text(
        "Não há nenhum jogo com dicas ativo neste grupo."
    )


# ============================================================
# COMANDO /PULAR
# ============================================================

async def pular(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    jogo = JOGO_ATIVO.get(chat_id)

    if jogo == "adivinha" and chat_id in adivinha.PARTIDAS:
        await adivinha.pular_tema(update, context)
        return

    if jogo == "emoji" and chat_id in emoji.PARTIDAS:
        await emoji.pular(update, context)

        if chat_id not in emoji.PARTIDAS:
            JOGO_ATIVO.pop(chat_id, None)

        return

    if jogo == "vdd":
        await update.effective_message.reply_text(
            "🎭 Para avançar no Verdade ou Desafio, "
            "termine a rodada e use /ok. Para encerrar, use /parar."
        )
        return

    JOGO_ATIVO.pop(chat_id, None)

    await update.effective_message.reply_text(
        "Não há nenhum jogo ativo para pular neste grupo."
    )


# ============================================================
# COMANDOS DO VERDADE OU DESAFIO
# ============================================================

async def entrar_vdd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if JOGO_ATIVO.get(chat_id) != "vdd":
        await update.effective_message.reply_text(
            "Não existe uma inscrição aberta. Use /vdd."
        )
        return

    await vd.entrar(update, context)


async def ok_vdd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if JOGO_ATIVO.get(chat_id) != "vdd":
        await update.effective_message.reply_text(
            "Não existe uma partida de Verdade ou Desafio ativa."
        )
        return

    await vd.ok(update, context)

    if chat_id not in vd.PARTIDAS:
        JOGO_ATIVO.pop(chat_id, None)


async def parar_vdd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if JOGO_ATIVO.get(chat_id) != "vdd":
        await update.effective_message.reply_text(
            "Não existe uma partida de Verdade ou Desafio ativa."
        )
        return

    await vd.parar(update, context)

    if chat_id not in vd.PARTIDAS:
        JOGO_ATIVO.pop(chat_id, None)


# ============================================================
# RECEBER RESPOSTAS DE ADIVINHA E EMOJI
# ============================================================

async def receber_resposta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    jogo = JOGO_ATIVO.get(chat_id)

    if jogo == "adivinha":
        if chat_id in adivinha.PARTIDAS:
            await adivinha.receber_palpite(update, context)
        else:
            JOGO_ATIVO.pop(chat_id, None)

        return

    if jogo == "emoji":
        if chat_id in emoji.PARTIDAS:
            await emoji.receber_resposta(update, context)
        else:
            JOGO_ATIVO.pop(chat_id, None)

        return


# ============================================================
# MENU PRINCIPAL
# ============================================================

TEXTO_JOGOS = (
    "🌑 MINDSHADE — JOGOS\n\n"
    "🎭 /vdd — Verdade ou Desafio\n"
    "🧩 /adivinha — Jogo de adivinhação\n"
    "🎬 /emoji — Adivinhar filmes, desenhos e outros por emojis\n\n"
    "💡 /dica — Pedir uma dica\n"
    "⏭️ /pular — Pular o desafio ou tema\n"
    "🏆 /ranking — Ver o ranking do grupo\n\n"
    "🕶️ /anonimo — Enviar mensagem anônima pelo privado do bot\n\n"
    "Use /jogos para mostrar esta lista novamente."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "🌑 BEM-VINDO AO MINDSHADE!\n\n"
        "Prepare-se para jogar, desafiar os amigos e se divertir!\n\n"
        + TEXTO_JOGOS
    )


async def jogos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(TEXTO_JOGOS)


# ============================================================
# RANKING
# ============================================================

async def ranking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat

    if chat.type not in ("group", "supergroup"):
        await update.effective_message.reply_text(
            "🏆 O ranking deve ser consultado dentro do grupo."
        )
        return

    jogadores = estado.obter_ranking(chat.id)

    if not jogadores:
        await update.effective_message.reply_text(
            "🏆 Ainda não existem pontos neste grupo.\n\n"
            "Comecem a jogar para aparecer no ranking!"
        )
        return

    linhas = ["🏆 RANKING MINDSHADE\n"]

    for posicao, jogador in enumerate(jogadores[:20], start=1):
        linhas.append(
            f"{posicao}º {jogador['nome']} — {jogador['pontos']} pontos"
        )

    await update.effective_message.reply_text("\n".join(linhas))


# ============================================================
# REGISTRAR TODOS OS COMANDOS
# ============================================================

def criar_aplicacao():
    app = Application.builder().token(TOKEN).build()

    grupos = filters.ChatType.GROUPS

    # Menu
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jogos", jogos))

    # Ranking
    app.add_handler(CommandHandler("ranking", ranking))

    # Início dos jogos
    app.add_handler(CommandHandler("vdd", iniciar_vdd, filters=grupos))
    app.add_handler(CommandHandler("adivinha", iniciar_adivinha, filters=grupos))
    app.add_handler(CommandHandler("emoji", iniciar_emoji, filters=grupos))

    # Comandos centrais
    app.add_handler(CommandHandler("dica", dica, filters=grupos))
    app.add_handler(CommandHandler("pular", pular, filters=grupos))

    # Comandos do Verdade ou Desafio
    app.add_handler(CommandHandler("entrar", entrar_vdd, filters=grupos))
    app.add_handler(CommandHandler("ok", ok_vdd, filters=grupos))
    app.add_handler(CommandHandler("parar", parar_vdd, filters=grupos))

    # Botões do Verdade ou Desafio
    app.add_handler(
        CallbackQueryHandler(vd.escolher, pattern=r"^vdd\|")
    )

    app.add_handler(
        CallbackQueryHandler(vd.escolher_alvo, pattern=r"^alvo\|")
    )

    app.add_handler(
        CallbackQueryHandler(vd.escolher_alvo_final, pattern=r"^alvofinal\|")
    )

    # Um único recebimento de mensagens para os palpites.
    app.add_handler(
        MessageHandler(
            grupos & filters.TEXT & ~filters.COMMAND,
            receber_resposta,
        )
    )

    # Modo anônimo
    anonimo.registrar(app)

    return app


# ============================================================
# INICIALIZAÇÃO NO RENDER
# ============================================================

async def executar_webhook(app):
    """Inicia o bot e mantém o processo ativo no Render."""
    await app.initialize()

    try:
        await app.updater.start_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path="telegram",
            webhook_url=f"{RENDER_URL}/telegram",
            secret_token=WEBHOOK_SECRET,
            drop_pending_updates=True,
        )

        await app.start()
        logger.info("MINDSHADE iniciado e aguardando atualizações do Telegram.")

        # Mantém o processo ativo enquanto o serviço estiver em execução.
        await asyncio.Event().wait()

    finally:
        if app.updater and app.updater.running:
            await app.updater.stop()
        if app.running:
            await app.stop()
        await app.shutdown()


def main():
    if not TOKEN:
        raise RuntimeError(
            "Falta configurar BOT_TOKEN nas variáveis de ambiente do Render."
        )

    if not WEBHOOK_SECRET:
        raise RuntimeError(
            "Falta configurar WEBHOOK_SECRET nas variáveis de ambiente do Render."
        )

    if not RENDER_URL:
        raise RuntimeError(
            "Falta configurar RENDER_EXTERNAL_URL nas variáveis de ambiente do Render."
        )

    if not RENDER_URL.startswith("https://"):
        raise RuntimeError(
            "RENDER_EXTERNAL_URL precisa começar com https://."
        )

    if not 1 <= len(WEBHOOK_SECRET) <= 256:
        raise RuntimeError(
            "WEBHOOK_SECRET precisa ter entre 1 e 256 caracteres."
        )

    app = criar_aplicacao()
    asyncio.run(executar_webhook(app))


if __name__ == "__main__":
    main()
