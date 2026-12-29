
import os
import logging
import random
import unicodedata
import asyncio

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
PORT = int(os.environ.get("PORT", "10000"))

VERDADES = [
    "Qual foi sua maior vergonha?",
    "Você já mentiu para alguém deste grupo?",
    "Qual é seu maior medo?",
    "Quem do grupo você gostaria de conhecer melhor?",
    "Qual foi sua paixão mais inesperada?",
]

DESAFIOS = [
    "Mande um emoji que represente seu humor agora.",
    "Fale uma qualidade de alguém do grupo.",
    "Escreva uma frase como se fosse um vilão.",
    "Conte uma situação engraçada que viveu.",
    "Deixe outra pessoa escolher seu próximo emoji.",
]

PERGUNTAS = [
    ("O que tem dentes, mas não morde?", "pente"),
    ("O que sobe e nunca desce?", "idade"),
    ("Quanto mais tira, maior fica. O que é?", "buraco"),
    ("O que tem mãos, mas não pode bater palmas?", "relogio"),
]

PONTOS = {}


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    ).strip()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🖤 Bem-vindo ao MINDSHADE!\n\n"
        "Um mundo de jogos, desafios e mistérios.\n\n"
        "🎭 /vd - Verdade ou Desafio\n"
        "🧩 /adivinha - Adivinhe a resposta\n"
        "🎲 /emoji - Desafio de emojis\n"
        "🏆 /ranking - Ver pontuação\n"
        "❔ /jogos - Ver todos os jogos"
    )


async def jogos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🖤 JOGOS MINDSHADE\n\n"
        "/vd - Verdade ou Desafio\n"
        "/adivinha - Charadas\n"
        "/emoji - Desafio de emojis\n"
        "/ranking - Ranking do grupo"
    )


async def vd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if random.choice([True, False]):
        texto = "🎭 VERDADE 🗣️\n\n" + random.choice(VERDADES)
    else:
        texto = "🔥 DESAFIO\n\n" + random.choice(DESAFIOS)

    await update.message.reply_text(texto)


async def adivinha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pergunta, resposta = random.choice(PERGUNTAS)
    context.chat_data["resposta"] = resposta

    await update.message.reply_text(
        f"🧩 CHARADA\n\n{pergunta}\n\n"
        "Responda aqui no grupo!"
    )


async def emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    desafios = [
        "🐱👑 — Que personagem é esse?",
        "🌧️☂️ — O que combina com esses emojis?",
        "🚀🌕 — Para onde estamos indo?",
        "🍕❤️ — Qual é a sua interpretação?",
        "🦁👑 — Que filme esses emojis representam?",
    ]

    await update.message.reply_text(
        "🎲 DESAFIO DE EMOJIS\n\n" + random.choice(desafios)
    )


async def ranking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    dados = PONTOS.get(chat_id, {})

    if not dados:
        await update.message.reply_text("🏆 O ranking ainda está vazio!")
        return

    ordenado = sorted(dados.items(), key=lambda item: item[1], reverse=True)
    texto = "🏆 RANKING MINDSHADE\n\n"

    for posicao, (nome, pontos) in enumerate(ordenado[:10], 1):
        texto += f"{posicao}. {nome} — {pontos} pontos\n"

    await update.message.reply_text(texto)


async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resposta = context.chat_data.get("resposta")

    if not resposta or not update.message or not update.message.text:
        return

    tentativa = normalizar(update.message.text)

    if tentativa == normalizar(resposta):
        usuario = update.effective_user
        chat_id = update.effective_chat.id
        nome = usuario.first_name

        PONTOS.setdefault(chat_id, {})
        PONTOS[chat_id][nome] = PONTOS[chat_id].get(nome, 0) + 1

        context.chat_data.pop("resposta", None)

        await update.message.reply_text(
            f"🎉 Parabéns, {nome}!\n"
            "Você acertou e ganhou 1 ponto!"
        )


def main():
    asyncio.set_event_loop(asyncio.new_event_loop())

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jogos", jogos))
    app.add_handler(CommandHandler("vd", vd))
    app.add_handler(CommandHandler("adivinha", adivinha))
    app.add_handler(CommandHandler("emoji", emoji))
    app.add_handler(CommandHandler("ranking", ranking))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
    )

    print("MINDSHADE iniciado com webhook!")

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path="telegram",
        webhook_url=f"{RENDER_URL}/telegram",
        secret_token=WEBHOOK_SECRET,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
