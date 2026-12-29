
import random
import re
import unicodedata
import logging
from difflib import SequenceMatcher

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logger = logging.getLogger(__name__)

# ==================================================
# TEMAS E RESPOSTAS
# Cada tema tem 10 respostas.
# ==================================================

TEMAS = {
    "Jogadores de futebol": [
        "Messi", "Cristiano Ronaldo", "Neymar",
        "Mbappe", "Haaland", "Vinicius Junior",
        "Ronaldinho", "Kaka", "Marta", "Pele"
    ],

    "Animais": [
        "Leao", "Girafa", "Macaco", "Elefante",
        "Tartaruga", "Cachorro", "Coelho",
        "Pinguim", "Crocodilo", "Golfinho"
    ],

    "Cores": [
        "Amarelo", "Vermelho", "Azul", "Verde",
        "Roxo", "Laranja", "Rosa", "Marrom",
        "Branco", "Cinza"
    ],

    "Objetos": [
        "Celular", "Espelho", "Relogio", "Tesoura",
        "Cadeira", "Ventilador", "Travesseiro",
        "Controle", "Mochila", "Garrafa"
    ],

    "Frutas": [
        "Abacaxi", "Morango", "Melancia", "Banana",
        "Manga", "Uva", "Pessego", "Ameixa",
        "Maracuja", "Pitaya"
    ],

    "Paises": [
        "Brasil", "Argentina", "Portugal", "Japao",
        "Alemanha", "Franca", "Italia", "Mexico",
        "Australia", "Canada"
    ],

    "Comidas": [
        "Lasanha", "Pizza", "Hamburguer", "Feijoada",
        "Strogonoff", "Sushi", "Pastel", "Panqueca",
        "Churrasco", "Coxinha"
    ],

    "Profissoes": [
        "Medico", "Professor", "Advogado", "Dentista",
        "Bombeiro", "Jornalista", "Veterinario",
        "Arquiteto", "Fotografo", "Enfermeiro"
    ],

    "Times de futebol": [
        "Corinthians", "Palmeiras", "Santos",
        "Flamengo", "Sao Paulo", "Gremio",
        "Cruzeiro", "Botafogo", "Barcelona", "Real Madrid"
    ],

    "Series brasileiras": [
        "Sintonia", "A Grande Familia", "Cidade Invisivel",
        "Sob Pressao", "Os Outros", "Bom Dia Veronica",
        "Irmandade", "Cangaço Novo", "3 Por Cento",
        "Toma La Da Ca"
    ],

    "Series internacionais": [
        "Friends", "Dark", "Breaking Bad", "The Walking Dead",
        "Stranger Things", "The Vampire Diaries",
        "Euphoria", "La Casa de Papel",
        "Game of Thrones", "Prison Break"
    ],

    "Filmes": [
        "Titanic", "Avatar", "Interestelar",
        "Crepusculo", "Barbie", "Coringa",
        "A Origem", "Frozen", "Shrek", "Divertida Mente"
    ],

    "Cantoras brasileiras": [
        "Anitta", "Ivete Sangalo", "Ludmilla",
        "Luisa Sonza", "Marilia Mendonca",
        "Iza", "Pabllo Vittar", "Claudia Leitte",
        "Maiara", "Simone Mendes"
    ],

    "Cantores brasileiros": [
        "Jao", "Luan Santana", "Gusttavo Lima",
        "Michel Telo", "Thiaguinho", "Ferrugem",
        "Zezé Di Camargo", "Wesley Safadao",
        "Daniel", "Seu Jorge"
    ],

    "Cantoras internacionais": [
        "Taylor Swift", "Ariana Grande", "Rihanna",
        "Beyonce", "Lady Gaga", "Lana Del Rey",
        "Adele", "Dua Lipa", "Madonna", "Sabrina Carpenter"
    ],

    "Cantores internacionais": [
        "Justin Bieber", "Zayn", "The Weeknd",
        "Harry Styles", "Bruno Mars", "Ed Sheeran",
        "Shawn Mendes", "Drake", "Eminem", "Post Malone"
    ],

    "Musicas do Justin Bieber": [
        "Baby", "Sorry", "Ghost", "Peaches",
        "Love Yourself", "Yummy", "Company",
        "Intentions", "Boyfriend", "One Less Lonely Girl"
    ],

    "Musicas da Lana Del Rey": [
        "Summertime Sadness", "Young and Beautiful",
        "Video Games", "Born to Die", "Blue Jeans",
        "West Coast", "Say Yes to Heaven",
        "Brooklyn Baby", "Cinnamon Girl", "Diet Mountain Dew"
    ],

    "Musicas do Zayn": [
        "Pillowtalk", "Dusk Till Dawn", "Like I Would",
        "Let Me", "Sour Diesel", "Better",
        "Vibez", "I Dont Wanna Live Forever",
        "Still Got Time", "There You Are"
    ],

    "Musicas do Luan Santana": [
        "Meteoro", "Te Esperando", "Sinais",
        "Amar Nao E Pecado", "Tudo Que Voce Quiser",
        "Chuva de Arroz", "Morena", "Abalo Emocional",
        "Coração Cigano", "Escreve Ai"
    ],

    "Musicas da Anitta": [
        "Show das Poderosas", "Bang", "Envolver",
        "Girl from Rio", "Downtown", "Paradinha",
        "Vai Malandra", "Medicina", "Versions of Me",
        "Boys Dont Cry"
    ],

    "Musicas da Luisa Sonza": [
        "Modo Turbo", "Braba", "Anaconda",
        "Penhasco", "Cachorrinhas", "Campo de Morango",
        "Sagrado Profano", "Chico", "Hotel Caro",
        "Principalmente Me Sinto Arrasada"
    ],

    "Musicas do Jao": [
        "Imaturo", "Me Beija com Raiva", "Idiota",
        "A Rua", "Coringa", "Meninos e Meninas",
        "Santo", "Alcool", "Relacao a Dois", "Pilantra"
    ],

    "Marcas famosas": [
        "Nike", "Adidas", "Samsung", "Apple",
        "Coca Cola", "McDonalds", "Gucci",
        "Prada", "Puma", "Lacoste"
    ],

    "Personagens": [
        "Harry Potter", "Homem Aranha", "Batman",
        "Cinderela", "Mickey Mouse", "Shrek",
        "Hulk", "Elsa", "Barbie", "Superman"
    ],
}


# ==================================================
# ESTADO DAS PARTIDAS
# ==================================================

PARTIDAS = {}

TEMAS_USADOS = {}
RESPOSTAS_USADAS = {}


# ==================================================
# NORMALIZAÇÃO DAS RESPOSTAS
# ==================================================

def normalizar(texto):
    texto = texto.lower().strip()

    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        letra for letra in texto
        if unicodedata.category(letra) != "Mn"
    )

    texto = re.sub(r"[^a-z0-9 ]", "", texto)
    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


def resposta_correta(palpite, resposta):
    palpite = normalizar(palpite)
    resposta = normalizar(resposta)

    if palpite == resposta:
        return True

    # Aceita um pequeno erro de digitação.
    if abs(len(palpite) - len(resposta)) > 1:
        return False

    if min(len(palpite), len(resposta)) < 5:
        return False

    return SequenceMatcher(
        None, palpite, resposta
    ).ratio() >= 0.88


# ==================================================
# MÁSCARAS E DICAS
# ==================================================

def criar_mascara(resposta):
    return [
        "_" if letra.isalpha() else letra
        for letra in resposta
    ]


def revelar_letras(partida):
    for item in partida["respostas"]:
        if item["acertada"]:
            continue

        resposta = item["resposta"]
        mascara = item["mascara"]

        escondidas = [
            i for i, letra in enumerate(resposta)
            if letra.isalpha() and mascara[i] == "_"
        ]

        # Nunca revela a palavra inteira.
        quantidade_letras = sum(
            letra.isalpha() for letra in resposta
        )

        ja_reveladas = quantidade_letras - len(escondidas)
        restantes = quantidade_letras - 1 - ja_reveladas

        quantidade = min(2, restantes)

        if quantidade <= 0:
            continue

        escolhidas = random.sample(
            escondidas,
            min(quantidade, len(escondidas))
        )

        for posicao in escolhidas:
            mascara[posicao] = resposta[posicao]


def mostrar_respostas(partida):
    linhas = []

    for numero, item in enumerate(
        partida["respostas"], start=1
    ):
        mascara = " ".join(item["mascara"])
        linhas.append(f"{numero}. {mascara}")

    return "\n".join(linhas)


# ==================================================
# SORTEIO DO TEMA
# ==================================================

def sortear_tema(chat_id):
    usados = TEMAS_USADOS.setdefault(chat_id, set())

    disponiveis = [
        tema for tema in TEMAS
        if tema not in usados
    ]

    if not disponiveis:
        usados.clear()
        disponiveis = list(TEMAS.keys())

    tema = random.choice(disponiveis)
    usados.add(tema)

    respostas_disponiveis = [
        resposta for resposta in TEMAS[tema]
        if normalizar(resposta)
        not in RESPOSTAS_USADAS.setdefault(chat_id, set())
    ]

    if len(respostas_disponiveis) < 10:
        # Se o banco daquele tema acabou, libera as respostas
        # desse tema para uma nova seleção.
        respostas_disponiveis = TEMAS[tema]

    respostas = random.sample(respostas_disponiveis, 10)

    for resposta in respostas:
        RESPOSTAS_USADAS[chat_id].add(normalizar(resposta))

    return tema, respostas


# ==================================================
# PONTUAÇÃO
# ==================================================

def adicionar_pontos(chat_id, usuario, nome, pontos):
    try:
        import estado

        estado.adicionar_pontos(
            chat_id,
            usuario,
            nome,
            pontos
        )

    except (ImportError, AttributeError):
        logger.warning(
            "Ranking ainda não conectado ao estado.py"
        )


def pontos_da_rodada(dicas):
    tabela = {
        0: 30,
        1: 20,
        2: 10,
        3: 5,
    }

    return tabela[dicas]


# ==================================================
# INICIAR JOGO
# ==================================================

async def adivinha(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    chat_id = update.effective_chat.id

    if chat_id in PARTIDAS:
        await update.message.reply_text(
            "Já existe uma partida de Adivinha em andamento! "
            "Tente descobrir as palavras ou digite pular."
        )
        return

    tema, respostas = sortear_tema(chat_id)

    partida = {
        "tema": tema,
        "dicas": 0,
        "respostas": []
    }

    for resposta in respostas:
        partida["respostas"].append({
            "resposta": resposta,
            "mascara": criar_mascara(resposta),
            "acertada": False,
            "acertou_por": None,
        })

    PARTIDAS[chat_id] = partida

    mensagem = (
        "🎮 ADIVINHA!\n\n"
        f"🎯 TEMA: {tema.upper()}\n\n"
        f"{mostrar_respostas(partida)}\n\n"
        "🏆 Pontuação por resposta:\n"
        "Sem dicas: 30 pontos\n\n"
        "💡 Digite /dica para revelar letras.\n"
        "🔄 Digite pular para trocar de tema."
    )

    await update.message.reply_text(mensagem)


# ==================================================
# PEDIR DICA
# ==================================================

async def dica(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    chat_id = update.effective_chat.id

    partida = PARTIDAS.get(chat_id)

    if not partida:
        await update.message.reply_text(
            "Não tem nenhuma partida acontecendo. "
            "Digite /adivinha para começar!"
        )
        return

    if partida["dicas"] >= 3:
        await update.message.reply_text(
            "Você já usou as 3 dicas disponíveis! 😅"
        )
        return

    partida["dicas"] += 1

    revelar_letras(partida)

    pontos = pontos_da_rodada(partida["dicas"])

    mensagem = (
        f"💡 DICA {partida['dicas']} DE 3\n\n"
        f"{mostrar_respostas(partida)}\n\n"
        f"🏆 Cada acerto agora vale {pontos} pontos."
    )

    await update.message.reply_text(mensagem)


# ==================================================
# PULAR TEMA
# ==================================================

async def pular_tema(update, context):
    chat_id = update.effective_chat.id

    if chat_id not in PARTIDAS:
        return

    tema, respostas = sortear_tema(chat_id)

    partida = {
        "tema": tema,
        "dicas": 0,
        "respostas": []
    }

    for resposta in respostas:
        partida["respostas"].append({
            "resposta": resposta,
            "mascara": criar_mascara(resposta),
            "acertada": False,
            "acertou_por": None,
        })

    PARTIDAS[chat_id] = partida

    mensagem = (
        "🔄 TEMA PULADO!\n\n"
        f"🎯 NOVO TEMA: {tema.upper()}\n\n"
        f"{mostrar_respostas(partida)}\n\n"
        "🏆 Cada resposta vale 30 pontos.\n"
        "💡 Digite /dica para pedir uma dica."
    )

    await update.message.reply_text(mensagem)


# ==================================================
# VERIFICAR PALPITES
# ==================================================

async def receber_palpite(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    chat_id = update.effective_chat.id
    usuario = update.effective_user

    partida = PARTIDAS.get(chat_id)

    if not partida:
        return

    palpite = update.message.text.strip()

    if normalizar(palpite) == "pular":
        await pular_tema(update, context)
        return

    for item in partida["respostas"]:

        if item["acertada"]:
            continue

        if resposta_correta(
            palpite,
            item["resposta"]
        ):
            item["acertada"] = True
            item["acertou_por"] = usuario.id

            pontos = pontos_da_rodada(
                partida["dicas"]
            )

            nome = usuario.full_name

            adicionar_pontos(
                chat_id,
                usuario.id,
                nome,
                pontos
            )

            await update.message.reply_text(
                f"🎉 {nome} acertou!\n\n"
                f"✅ Resposta: {item['resposta']}\n"
                f"🏆 +{pontos} pontos!"
            )

            # Verifica se todas foram descobertas.
            if all(
                resposta["acertada"]
                for resposta in partida["respostas"]
            ):
                del PARTIDAS[chat_id]

                await update.message.reply_text(
                    "🏆 FIM DA RODADA!\n\n"
                    "Todas as 10 respostas foram descobertas!\n"
                    "Digite /adivinha para jogar novamente."
                )

            return


# ==================================================
# RESETAR HISTÓRICO DA SESSÃO
# Será chamado pelo estado.py ao iniciar nova sessão.
# ==================================================

def resetar_historico(chat_id):
    TEMAS_USADOS.pop(chat_id, None)
    RESPOSTAS_USADAS.pop(chat_id, None)
    PARTIDAS.pop(chat_id, None)


# ==================================================
# REGISTRAR COMANDOS NO BOT
# ==================================================

def registrar(app: Application):

    app.add_handler(
        CommandHandler("adivinha", adivinha)
    )

    app.add_handler(
        CommandHandler("dica", dica)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT
            & ~filters.COMMAND
            & filters.ChatType.GROUPS,
            receber_palpite
        )
    )
