
import asyncio
import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)


# ==========================================
# BANCO DE PERGUNTAS
# ==========================================

VERDADES = [
    "Você já traiu alguém?",
    "Você já chorou por causa de um ex?",
    "Qual foi a maior mentira que você contou em um relacionamento?",
    "Você já se apaixonou por alguém que não devia?",
    "Você já sentiu ciúmes de alguém deste grupo?",
    "Quem daqui você acha mais atraente?",
    "Você já teve vontade de beijar alguém deste grupo?",
    "Qual foi sua maior vergonha amorosa?",
    "Você já ficou com duas pessoas na mesma noite?",
    "Você já escondeu alguma coisa de alguém com quem se relacionava?",
    "Qual foi a coisa mais ousada que você já fez por atração?",
    "Você já teve um relacionamento secreto?",
    "Você já voltou com alguém sabendo que era uma péssima ideia?",
    "Você já ficou com alguém e se arrependeu logo depois?",
    "Qual foi a maior loucura que você já fez por amor?",
    "Você já teve um crush em alguém comprometido?",
    "Você já stalkeou um ex nas redes sociais?",
    "Você já fingiu gostar de alguém?",
    "Você já teve interesse em duas pessoas ao mesmo tempo?",
    "Qual é uma coisa sobre você que ninguém deste grupo sabe?",
    "Você já mentiu para escapar de um encontro?",
    "Você já beijou alguém e não contou para ninguém?",
    "Qual foi a mensagem mais ousada que você já enviou?",
    "Você já teve uma paixão não correspondida?",
    "Você já sentiu atração por alguém muito próximo?",
    "Qual é a coisa mais vergonhosa que você já fez para chamar atenção?",
    "Você já teve uma fantasia que nunca contou a ninguém?",
    "Você já se arrependeu de ter terminado um relacionamento?",
    "Quem deste grupo você escolheria para um encontro?",
    "Você já teve vontade de ficar com alguém que está aqui?",
    "Qual foi sua experiência mais marcante em um relacionamento?",
    "Você já mentiu sobre seu passado amoroso?",
    "Você prefere dominar ou ser dominado(a)?",
    "Qual é sua maior curiosidade íntima?",
    "Você já teve um encontro que terminou de um jeito inesperado?",
    "Qual pessoa deste grupo mais despertou sua curiosidade?",
    "Você já beijou alguém só por curiosidade?",
    "Você já teve um segredo que quase foi descoberto?",
    "Qual foi a maior decepção que já teve com alguém?",
    "Você já se envolveu com alguém sabendo que poderia dar problema?",
]


# ==========================================
# BANCO DE DESAFIOS
# ==========================================

# {alvo} será substituído pelo nome de outra pessoa sorteada.

DESAFIOS = [
    "Dê um selinho em {alvo}.",
    "Dê um beijo de língua em {alvo}.",
    "Dê um beijo no pescoço de {alvo}.",
    "Dê um cheiro no cangote de {alvo}.",
    "Beije os pés de {alvo}.",
    "Dê um beijo na testa de {alvo}.",
    "Faça um striptease para {alvo}.",
    "Faça uma dança sensual para {alvo}.",
    "Faça uma lap dance para {alvo}.",
    "Faça uma declaração de amor para {alvo}.",
    "Peça {alvo} em casamento.",
    "Faça uma cantada bem ousada para {alvo}.",
    "Finja que está completamente apaixonado(a) por {alvo}.",
    "Faça uma cena de ciúmes envolvendo {alvo}.",
    "Implore por um beijo de {alvo}.",
    "Faça uma proposta romântica para {alvo}.",
    "Sussurre uma frase provocante no ouvido de {alvo}.",
    "Finja que está tentando reconquistar {alvo}.",
    "Faça uma serenata para {alvo}.",
    "Faça uma cena de primeiro encontro com {alvo}.",
    "Declare seu amor por {alvo} como em uma novela mexicana.",
    "Faça uma cena de despedida dramática com {alvo}.",
    "Finja que está disputando o amor de {alvo}.",
    "Faça uma cantada usando o nome de {alvo}.",
    "Finja que acabou de descobrir uma traição de {alvo}.",
    "Faça uma cena de reconciliação com {alvo}.",
    "Finja que está em um encontro secreto com {alvo}.",
    "Faça uma declaração apaixonada de joelhos para {alvo}.",
    "Faça uma dança provocante para {alvo}.",
    "Finja que está pedindo uma segunda chance a {alvo}.",

    "Publique no X o que você está com vontade de dar.",
    "Tire um print do último turno que você mandou para alguém.",
    "Tire um print do último flerte que você fez no Direct.",
    "Mostre a última cantada que você enviou por mensagem.",
    "Conte uma fofoca sobre alguém do grupo.",
    "Conte uma coisa sobre você que ninguém deste grupo saiba.",
    "Revele uma vergonha amorosa sua.",
    "Confesse uma mentira que já contou em um relacionamento.",
    "Conte uma situação constrangedora que gostaria de esquecer.",
    "Revele uma primeira impressão que teve de alguém daqui.",
    "Conte uma coisa que já fez escondido(a).",
    "Faça uma declaração de amor usando somente emojis.",
    "Escreva uma cantada tão ruim que deveria ser proibida.",
    "Faça uma serenata improvisada.",
    "Finja que está terminando um casamento de 20 anos.",
    "Faça uma declaração dramática como se estivesse em uma novela.",
    "Escreva uma biografia de aplicativo de namoro como se estivesse desesperado(a).",
    "Faça uma confissão amorosa sem mencionar nomes.",
    "Publique uma indireta de duplo sentido.",
    "Faça uma legenda de casal para uma foto fictícia com alguém sorteado.",
    "Faça uma montagem fictícia como se estivesse namorando {alvo}.",
    "Escreva uma mensagem de término extremamente dramática para {alvo}.",
    "Faça uma cantada tão cafona que {alvo} não saberia como responder.",
    "Finja que está implorando para {alvo} não te abandonar.",
]


# ==========================================
# CONTROLE DAS PARTIDAS
# ==========================================

PARTIDAS = {}


def nome_usuario(user):
    return user.first_name or user.username or "Jogador"


def sortear_jogador(partida):
    jogadores = list(partida["jogadores"].values())

    if len(jogadores) < 2:
        return None

    anteriores = [
        jogador for jogador in jogadores
        if jogador["id"] != partida.get("ultimo_jogador")
    ]

    escolhido = random.choice(anteriores or jogadores)
    partida["ultimo_jogador"] = escolhido["id"]

    return escolhido


def sortear_alvo(partida, jogador):
    outros = [
        pessoa for pessoa in partida["jogadores"].values()
        if pessoa["id"] != jogador["id"]
    ]

    return random.choice(outros) if outros else None


async def iniciar_rodada(bot, chat_id):
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        return

    jogador = sortear_jogador(partida)

    if not jogador:
        await bot.send_message(
            chat_id,
            "Não há participantes suficientes para continuar."
        )
        return

    partida["jogador_atual"] = jogador["id"]
    partida["aguardando_escolha"] = True
    partida["aguardando_ok"] = False

    botoes = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "❤️ VERDADE",
                callback_data=f"vdd|{chat_id}|verdade"
            ),
            InlineKeyboardButton(
                "😈 DESAFIO",
                callback_data=f"vdd|{chat_id}|desafio"
            ),
        ]
    ])

    await bot.send_message(
        chat_id,
        f"🎲 É a sua vez, {jogador['nome']}!\n\n"
        "Escolha: verdade ou desafio?",
        reply_markup=botoes
    )


async def fechar_inscricoes(bot, chat_id):
    await asyncio.sleep(30)

    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        return

    partida["inscricoes_abertas"] = False

    jogadores = list(partida["jogadores"].values())

    if len(jogadores) < 2:
        await bot.send_message(
            chat_id,
            "😕 Precisamos de pelo menos 2 participantes. "
            "Inicie outra partida com /vdd."
        )
        PARTIDAS.pop(chat_id, None)
        return

    lista = "\n".join(
        f"• {jogador['nome']}" for jogador in jogadores
    )

    await bot.send_message(
        chat_id,
        "🔒 INSCRIÇÕES ENCERRADAS!\n\n"
        f"Participantes:\n{lista}\n\n"
        "Que comecem os jogos! 😈"
    )

    await iniciar_rodada(bot, chat_id)


# ==========================================
# COMANDO /VDD
# ==========================================

async def vdd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id in PARTIDAS and PARTIDAS[chat_id]["ativa"]:
        await update.message.reply_text(
            "Já existe uma partida acontecendo neste grupo!"
        )
        return

    PARTIDAS[chat_id] = {
        "ativa": True,
        "dono": update.effective_user.id,
        "jogadores": {},
        "inscricoes_abertas": True,
        "jogador_atual": None,
        "ultimo_jogador": None,
        "aguardando_escolha": False,
        "aguardando_ok": False,
        "verdades_usadas": set(),
        "desafios_usados": set(),
    }

    await update.message.reply_text(
        "🎭 VERDADE OU DESAFIO — MINDSHADE\n\n"
        "As inscrições estão abertas por 30 segundos!\n\n"
        "Digite /entrar para participar.\n"
        "Depois do sorteio, escolha entre VERDADE e DESAFIO.\n\n"
        "😈 Preparem-se!"
    )

    asyncio.create_task(
        fechar_inscricoes(context.bot, chat_id)
    )


# ==========================================
# COMANDO /ENTRAR
# ==========================================

async def entrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user = update.effective_user

    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        await update.message.reply_text(
            "Não existe uma partida aberta. Use /vdd."
        )
        return

    if not partida["inscricoes_abertas"]:
        await update.message.reply_text(
            "As inscrições já foram encerradas!"
        )
        return

    if user.id in partida["jogadores"]:
        await update.message.reply_text(
            "Você já está participando!"
        )
        return

    partida["jogadores"][user.id] = {
        "id": user.id,
        "nome": nome_usuario(user),
    }

    await update.message.reply_text(
        f"✅ {nome_usuario(user)} entrou no jogo!"
    )


# ==========================================
# ESCOLHA: VERDADE OU DESAFIO
# ==========================================

async def escolher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    partes = query.data.split("|")
    chat_id = int(partes[1])
    escolha = partes[2]

    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        await query.answer("Essa partida já terminou.", show_alert=True)
        return

    if not partida["aguardando_escolha"]:
        await query.answer("Essa escolha já foi feita.", show_alert=True)
        return

    if query.from_user.id != partida["jogador_atual"]:
        await query.answer(
            "Não é sua vez! Aguarde o sorteio.",
            show_alert=True
        )
        return

    partida["aguardando_escolha"] = False

    jogador = partida["jogadores"][query.from_user.id]

    if escolha == "verdade":
        disponiveis = [
            pergunta for pergunta in VERDADES
            if pergunta not in partida["verdades_usadas"]
        ]

        if not disponiveis:
            await query.answer()
            await query.message.reply_text(
                "As verdades acabaram nesta partida! "
                "Inicie outra para liberar todas novamente."
            )
            PARTIDAS.pop(chat_id, None)
            return

        pergunta = random.choice(disponiveis)
        partida["verdades_usadas"].add(pergunta)

        await query.answer()
        await query.message.reply_text(
            f"❤️ VERDADE!\n\n"
            f"{jogador['nome']}, {pergunta}\n\n"
            "Responda no grupo. Quando terminar, alguém pode enviar /ok."
        )

    else:
        disponiveis = [
            desafio for desafio in DESAFIOS
            if desafio not in partida["desafios_usados"]
        ]

        if not disponiveis:
            await query.answer()
            await query.message.reply_text(
                "Os desafios acabaram nesta partida! "
                "Inicie outra para liberar todos novamente."
            )
            PARTIDAS.pop(chat_id, None)
            return

        desafio = random.choice(disponiveis)
        partida["desafios_usados"].add(desafio)

        if "{alvo}" in desafio:
            alvo = sortear_alvo(partida, jogador)

            if not alvo:
                await query.answer()
                await query.message.reply_text(
                    "Não há outro participante para sortear."
                )
                return

            desafio = desafio.replace("{alvo}", alvo["nome"])

        await query.answer()
        await query.message.reply_text(
            f"😈 DESAFIO!\n\n"
            f"{jogador['nome']}, {desafio}\n\n"
            "É sua vez!"
        )

    partida["aguardando_ok"] = True


# ==========================================
# COMANDO /OK
# ==========================================

async def ok(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)

    if not partida or not partida["ativa"]:
        return

    if not partida["aguardando_ok"]:
        return

    partida["aguardando_ok"] = False

    await update.message.reply_text(
        "✅ Rodada concluída! Sorteando o próximo..."
    )

    await iniciar_rodada(context.bot, chat_id)


# ==========================================
# COMANDO /PARAR
# ==========================================

async def parar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)

    if not partida:
        await update.message.reply_text(
            "Não existe partida em andamento."
        )
        return

    if update.effective_user.id != partida["dono"]:
        await update.message.reply_text(
            "Somente quem iniciou a partida pode encerrá-la."
        )
        return

    PARTIDAS.pop(chat_id, None)

    await update.message.reply_text(
        "🛑 Partida encerrada!\n\n"
        "Obrigado por jogar Mindshade. 😈"
    )


# ==========================================
# REGISTRO DOS COMANDOS
# ==========================================

def registrar(app: Application):
    grupo = filters.ChatType.GROUPS

    app.add_handler(CommandHandler("vdd", vdd, filters=grupo))
    app.add_handler(CommandHandler("entrar", entrar, filters=grupo))
    app.add_handler(CommandHandler("ok", ok, filters=grupo))
    app.add_handler(CommandHandler("parar", parar, filters=grupo))

    app.add_handler(
        CallbackQueryHandler(escolher, pattern=r"^vdd\|")
    )
