
import os
import logging
import random

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

TOKEN = os.getenv("BOT_TOKEN")

# Banco inicial de perguntas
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
    tipo = random.choice(["VERDADE 🗣️", "DESAFIO 🔥"])
    if tipo.startswith("VERDADE"):
        pergunta = random.choice(VERDADES)
    else:
        pergunta = random.choice(DESAFIOS)

    await update.message.reply_text(f"🎭 {tipo}\n\n{pergunta}")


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
    ranking_chat = PONTOS.get(chat_id, {})

    if not ranking_chat:
        await update.message.reply_text(
            "🏆 O ranking ainda está vazio!"
        )
        return

    texto = "🏆 RANKING MINDSHADE\n\n"
    ordenado = sorted(
        ranking_chat.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    for posicao, (nome, pontos) in enumerate(ordenado[:10], 1):
        texto += f"{posicao}. {nome} — {pontos} pontos\n"

    await update.message.reply_text(texto)


async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    resposta = context.chat_data.get("resposta")
    if not resposta:
        return

    tentativa = update.message.text.strip().lower()
    tentativa = tentativa.replace("á", "a").replace("ã", "a")
    tentativa = tentativa.replace("é", "e").replace("ó", "o")

    if tentativa == resposta:
        usuario = update.effective_user
        nome = usuario.first_name
        chat_id = update.effective_chat.id

        PONTOS.setdefault(chat_id, {})
        PONTOS[chat_id][nome] = PONTOS[chat_id].get(nome, 0) + 1

        context.chat_data.pop("resposta", None)

        await update.message.reply_text(
            f"🎉 Parabéns, {nome}!\n"
            "Você acertou e ganhou 1 ponto!"
        )


def main():
    if not TOKEN:
        raise RuntimeError("A variável BOT_TOKEN não foi configurada.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jogos", jogos))
    app.add_handler(CommandHandler("vd", vd))
    app.add_handler(CommandHandler("adivinha", adivinha))
    app.add_handler(CommandHandler("emoji", emoji))
    app.add_handler(CommandHandler("ranking", ranking))

    app.add_handler(
        __import__("telegram.ext", fromlist=["MessageHandler"]).MessageHandler(
            __import__("telegram.ext", fromlist=["filters"]).filters.TEXT
            & ~__import__("telegram.ext", fromlist=["filters"]).filters.COMMAND,
            responder,
        )
    )

    print("MINDSHADE iniciado!")
    app.run_polling()


if __name__ == "__main__":
    main()
