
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
# 70 temas, com 10 respostas em cada tema.
# Banco total: 700 opções.
# ==================================================

TEMAS = {'Jogadores de futebol': ['Messi',
                          'Cristiano Ronaldo',
                          'Neymar',
                          'Mbappe',
                          'Haaland',
                          'Vinicius Junior',
                          'Ronaldinho',
                          'Kaka',
                          'Marta',
                          'Pele'],
 'Animais': ['Leao',
             'Girafa',
             'Macaco',
             'Elefante',
             'Tartaruga',
             'Cachorro',
             'Coelho',
             'Pinguim',
             'Crocodilo',
             'Golfinho'],
 'Cores': ['Amarelo',
           'Vermelho',
           'Azul',
           'Verde',
           'Roxo',
           'Laranja',
           'Rosa',
           'Marrom',
           'Branco',
           'Cinza'],
 'Objetos': ['Celular',
             'Espelho',
             'Relogio',
             'Tesoura',
             'Cadeira',
             'Ventilador',
             'Travesseiro',
             'Controle',
             'Mochila',
             'Garrafa'],
 'Frutas': ['Abacaxi',
            'Morango',
            'Melancia',
            'Banana',
            'Manga',
            'Uva',
            'Pessego',
            'Ameixa',
            'Maracuja',
            'Pitaya'],
 'Paises': ['Brasil',
            'Argentina',
            'Portugal',
            'Japao',
            'Alemanha',
            'Franca',
            'Italia',
            'Mexico',
            'Australia',
            'Canada'],
 'Comidas': ['Lasanha',
             'Pizza',
             'Hamburguer',
             'Feijoada',
             'Strogonoff',
             'Sushi',
             'Pastel',
             'Panqueca',
             'Churrasco',
             'Coxinha'],
 'Profissoes': ['Medico',
                'Professor',
                'Advogado',
                'Dentista',
                'Bombeiro',
                'Jornalista',
                'Veterinario',
                'Arquiteto',
                'Fotografo',
                'Enfermeiro'],
 'Times de futebol': ['Corinthians',
                      'Palmeiras',
                      'Santos',
                      'Flamengo',
                      'Sao Paulo',
                      'Gremio',
                      'Cruzeiro',
                      'Botafogo',
                      'Barcelona',
                      'Real Madrid'],
 'Series brasileiras': ['Sintonia',
                        'A Grande Familia',
                        'Cidade Invisivel',
                        'Sob Pressao',
                        'Os Outros',
                        'Bom Dia Veronica',
                        'Irmandade',
                        'Cangaco Novo',
                        '3 Por Cento',
                        'Toma La Da Ca'],
 'Series internacionais': ['Friends',
                           'Dark',
                           'Breaking Bad',
                           'The Walking Dead',
                           'Stranger Things',
                           'The Vampire Diaries',
                           'Euphoria',
                           'La Casa de Papel',
                           'Game of Thrones',
                           'Prison Break'],
 'Filmes': ['Titanic',
            'Avatar',
            'Interestelar',
            'Crepusculo',
            'Barbie',
            'Coringa',
            'A Origem',
            'Frozen',
            'Shrek',
            'Divertida Mente'],
 'Cantoras brasileiras': ['Anitta',
                          'Ivete Sangalo',
                          'Ludmilla',
                          'Luisa Sonza',
                          'Marilia Mendonca',
                          'Iza',
                          'Pabllo Vittar',
                          'Claudia Leitte',
                          'Maiara',
                          'Simone Mendes'],
 'Cantores brasileiros': ['Jao',
                          'Luan Santana',
                          'Gusttavo Lima',
                          'Michel Telo',
                          'Thiaguinho',
                          'Ferrugem',
                          'Zeze Di Camargo',
                          'Wesley Safadao',
                          'Daniel',
                          'Seu Jorge'],
 'Cantoras internacionais': ['Taylor Swift',
                             'Ariana Grande',
                             'Rihanna',
                             'Beyonce',
                             'Lady Gaga',
                             'Lana Del Rey',
                             'Adele',
                             'Dua Lipa',
                             'Madonna',
                             'Sabrina Carpenter'],
 'Cantores internacionais': ['Justin Bieber',
                             'Zayn',
                             'The Weeknd',
                             'Harry Styles',
                             'Bruno Mars',
                             'Ed Sheeran',
                             'Shawn Mendes',
                             'Drake',
                             'Eminem',
                             'Post Malone'],
 'Musicas do Justin Bieber': ['Baby',
                              'Sorry',
                              'Ghost',
                              'Peaches',
                              'Love Yourself',
                              'Yummy',
                              'Company',
                              'Intentions',
                              'Boyfriend',
                              'One Less Lonely Girl'],
 'Musicas da Lana Del Rey': ['Summertime Sadness',
                             'Young and Beautiful',
                             'Video Games',
                             'Born to Die',
                             'Blue Jeans',
                             'West Coast',
                             'Say Yes to Heaven',
                             'Brooklyn Baby',
                             'Cinnamon Girl',
                             'Diet Mountain Dew'],
 'Musicas do Zayn': ['Pillowtalk',
                     'Dusk Till Dawn',
                     'Like I Would',
                     'Let Me',
                     'Sour Diesel',
                     'Better',
                     'Vibez',
                     'I Dont Wanna Live Forever',
                     'Still Got Time',
                     'There You Are'],
 'Musicas do Luan Santana': ['Meteoro',
                             'Te Esperando',
                             'Sinais',
                             'Amar Nao E Pecado',
                             'Tudo Que Voce Quiser',
                             'Chuva de Arroz',
                             'Morena',
                             'Abalo Emocional',
                             'Coracao Cigano',
                             'Escreve Ai'],
 'Musicas da Anitta': ['Show das Poderosas',
                       'Bang',
                       'Envolver',
                       'Girl from Rio',
                       'Downtown',
                       'Paradinha',
                       'Vai Malandra',
                       'Medicina',
                       'Versions of Me',
                       'Boys Dont Cry'],
 'Musicas da Luisa Sonza': ['Modo Turbo',
                            'Braba',
                            'Anaconda',
                            'Penhasco',
                            'Cachorrinhas',
                            'Campo de Morango',
                            'Sagrado Profano',
                            'Chico',
                            'Hotel Caro',
                            'Principalmente Me Sinto Arrasada'],
 'Musicas do Jao': ['Imaturo',
                    'Me Beija com Raiva',
                    'Idiota',
                    'A Rua',
                    'Alem de Mim',
                    'Meninos e Meninas',
                    'Santo',
                    'Alcool',
                    'Relacao a Dois',
                    'Pilantra'],
 'Marcas famosas': ['Nike',
                    'Adidas',
                    'Samsung',
                    'Apple',
                    'Coca Cola',
                    'McDonalds',
                    'Gucci',
                    'Prada',
                    'Puma',
                    'Lacoste'],
 'Personagens': ['Harry Potter',
                 'Homem Aranha',
                 'Batman',
                 'Cinderela',
                 'Mickey Mouse',
                 'Hulk',
                 'Elsa',
                 'Superman',
                 'Mulher Maravilha',
                 'Capitao America'],
 'Desenhos animados': ['Bob Esponja',
                       'Pica Pau',
                       'Tom e Jerry',
                       'Scooby Doo',
                       'Coragem o Cao Covarde',
                       'Os Simpsons',
                       'Futurama',
                       'Hora de Aventura',
                       'Steven Universo',
                       'O Laboratorio de Dexter'],
 'Personagens Disney': ['Donald',
                        'Pateta',
                        'Minnie',
                        'Dumbo',
                        'Bambi',
                        'Pinocchio',
                        'Stitch',
                        'Mulan',
                        'Rapunzel',
                        'Moana'],
 'Princesas e personagens de contos': ['Bela Adormecida',
                                       'Branca de Neve',
                                       'Bela',
                                       'Ariel',
                                       'Jasmine',
                                       'Tiana',
                                       'Merida',
                                       'Pocahontas',
                                       'Chapeuzinho Vermelho',
                                       'Joao e Maria'],
 'Super herois': ['Homem de Ferro',
                  'Thor',
                  'Doutor Estranho',
                  'Pantera Negra',
                  'Deadpool',
                  'Wolverine',
                  'Flash',
                  'Aquaman',
                  'Lanterna Verde',
                  'Demolidor'],
 'Viloes': ['Coringa do Batman',
            'Thanos',
            'Loki',
            'Cruella',
            'Maleficent',
            'Scar',
            'Ursula',
            'Voldemort',
            'Darth Vader',
            'Freddy Krueger'],
 'Animes': ['Naruto',
            'One Piece',
            'Dragon Ball',
            'Demon Slayer',
            'Death Note',
            'Pokemon',
            'Attack on Titan',
            'Jujutsu Kaisen',
            'Sailor Moon',
            'Cavaleiros do Zodiaco'],
 'Games': ['Minecraft',
           'Roblox',
           'Fortnite',
           'Free Fire',
           'The Sims',
           'GTA',
           'FIFA',
           'Among Us',
           'God of War',
           'Mario Kart'],
 'Consoles e videogames': ['PlayStation',
                           'Xbox',
                           'Nintendo Switch',
                           'Game Boy',
                           'Mega Drive',
                           'Super Nintendo',
                           'Atari',
                           'Nintendo 64',
                           'PlayStation Portable',
                           'Dreamcast'],
 'Aplicativos': ['WhatsApp',
                 'Instagram',
                 'TikTok',
                 'YouTube',
                 'Spotify',
                 'Netflix',
                 'Telegram',
                 'Pinterest',
                 'Waze',
                 'Uber'],
 'Redes sociais': ['Facebook',
                   'Snapchat',
                   'LinkedIn',
                   'Reddit',
                   'Threads',
                   'Tumblr',
                   'Twitch',
                   'Discord',
                   'Kwai',
                   'X Twitter'],
 'Marcas de roupas': ['Hering',
                      'Renner',
                      'Riachuelo',
                      'C&A',
                      'Forever 21',
                      'H&M',
                      'Zara',
                      'Shein',
                      'Colcci',
                      'Farm'],
 'Marcas de carros': ['Volkswagen',
                      'Chevrolet',
                      'Fiat',
                      'Ford',
                      'Toyota',
                      'Honda',
                      'Hyundai',
                      'Renault',
                      'Peugeot',
                      'Jeep'],
 'Modelos de carros': ['Gol',
                       'Uno',
                       'Onix',
                       'HB20',
                       'Corolla',
                       'Civic',
                       'Compass',
                       'Kwid',
                       'Polo',
                       'Celta'],
 'Motos': ['Honda CG',
           'Biz',
           'Bros',
           'Fan',
           'Twister',
           'Yamaha Fazer',
           'Yamaha Factor',
           'XRE',
           'PCX',
           'NMax'],
 'Cidades brasileiras': ['Maceio',
                         'Rio de Janeiro',
                         'Salvador',
                         'Curitiba',
                         'Fortaleza',
                         'Recife',
                         'Manaus',
                         'Belem',
                         'Goiania',
                         'Campinas'],
 'Estados brasileiros': ['Acre',
                         'Alagoas',
                         'Amapa',
                         'Amazonas',
                         'Bahia',
                         'Ceara',
                         'Espirito Santo',
                         'Goias',
                         'Maranhao',
                         'Mato Grosso'],
 'Capitais do mundo': ['Londres',
                       'Lisboa',
                       'Paris',
                       'Roma',
                       'Berlim',
                       'Madri',
                       'Atenas',
                       'Dublin',
                       'Lima',
                       'Santiago'],
 'Pontos turisticos': ['Cristo Redentor',
                       'Torre Eiffel',
                       'Big Ben',
                       'Coliseu',
                       'Machu Picchu',
                       'Taj Mahal',
                       'Estatua da Liberdade',
                       'Pao de Acucar',
                       'Muralha da China',
                       'Cataratas do Iguacu'],
 'Esportes': ['Basquete',
              'Volei',
              'Natacao',
              'Tenis',
              'Handebol',
              'Ginastica',
              'Ciclismo',
              'Surfe',
              'Skate',
              'Atletismo'],
 'Clubes de futebol brasileiros': ['Fluminense',
                                   'Vasco',
                                   'Athletico Paranaense',
                                   'Ponte Preta',
                                   'Sport Recife',
                                   'Cuiaba',
                                   'America Mineiro',
                                   'Fortaleza Esporte Clube',
                                   'Bragantino',
                                   'Goias Esporte Clube'],
 'Selecoes de futebol': ['Uruguai',
                         'Chile',
                         'Colombia',
                         'Equador',
                         'Paraguai',
                         'Holanda',
                         'Belgica',
                         'Croacia',
                         'Marrocos',
                         'Coreia do Sul'],
 'Instrumentos musicais': ['Violao',
                           'Guitarra',
                           'Bateria',
                           'Piano',
                           'Teclado',
                           'Sanfona',
                           'Violino',
                           'Flauta',
                           'Saxofone',
                           'Ukulele'],
 'Comidas brasileiras': ['Acaraje',
                         'Pao de queijo',
                         'Moqueca',
                         'Vatapa',
                         'Tapioca',
                         'Escondidinho',
                         'Pamonha',
                         'Baião de dois',
                         'Cuscuz',
                         'Virado a paulista'],
 'Sobremesas': ['Brigadeiro',
                'Pudim',
                'Mousse',
                'Quindim',
                'Pavê',
                'Beijinho',
                'Romeu e Julieta',
                'Arroz doce',
                'Canjica',
                'Torta de limao'],
 'Doces e guloseimas': ['Paçoca',
                        'Pirulito',
                        'Bala de goma',
                        'Jujuba',
                        'Marshmallow',
                        'Algodao doce',
                        'Pé de moleque',
                        'Doce de leite',
                        'Goiabada',
                        'Bananada'],
 'Bebidas': ['Cafe',
             'Cha mate',
             'Suco de laranja',
             'Limonada',
             'Guarana',
             'Agua de coco',
             'Vitamina de banana',
             'Milk shake',
             'Chocolate quente',
             'Refrigerante'],
 'Lanches': ['Misto quente',
             'Cachorro quente',
             'Beirute',
             'X salada',
             'Empada',
             'Esfiha',
             'Quibe',
             'Tostex',
             'Wrap',
             'Tapioca recheada'],
 'Legumes': ['Abobora',
             'Abobrinha',
             'Berinjela',
             'Chuchu',
             'Pepino',
             'Beterraba',
             'Cenoura',
             'Nabo',
             'Rabanete',
             'Quiabo'],
 'Verduras e folhas': ['Alface',
                       'Rucula',
                       'Agriao',
                       'Couve',
                       'Espinafre',
                       'Repolho',
                       'Acelga',
                       'Escarola',
                       'Almeirao',
                       'Mostarda'],
 'Temperos': ['Alho',
              'Cebola',
              'Oregano',
              'Manjericao',
              'Alecrim',
              'Coentro',
              'Salsinha',
              'Cebolinha',
              'Colorau',
              'Cominho'],
 'Flores': ['Azaleia',
            'Tulipa',
            'Girassol',
            'Orquidea',
            'Margarida',
            'Hortensia',
            'Lirio',
            'Violeta',
            'Cravo',
            'Petunia'],
 'Arvores': ['Ipê',
             'Jequitiba',
             'Araucaria',
             'Mangueira',
             'Coqueiro',
             'Eucalipto',
             'Jatoba',
             'Paineira',
             'Sibipiruna',
             'Jacaranda'],
 'Insetos': ['Borboleta',
             'Abelha',
             'Formiga',
             'Joaninha',
             'Gafanhoto',
             'Louva a deus',
             'Besouro',
             'Libelula',
             'Mariposa',
             'Grilo'],
 'Aves': ['Arara',
          'Tucano',
          'Coruja',
          'Papagaio',
          'Canario',
          'Beija flor',
          'Flamingo',
          'Pavao',
          'Aguia',
          'Pardal'],
 'Animais marinhos': ['Tubarão',
                      'Polvo',
                      'Lula',
                      'Estrela do mar',
                      'Cavalo marinho',
                      'Foca',
                      'Leao marinho',
                      'Orca',
                      'Baleia azul',
                      'Arraia'],
 'Racas de cachorros': ['Labrador',
                        'Poodle',
                        'Bulldog',
                        'Golden Retriever',
                        'Shih Tzu',
                        'Rottweiler',
                        'Pug',
                        'Beagle',
                        'Dachshund',
                        'Border Collie'],
 'Racas de gatos': ['Siamês',
                    'Persa',
                    'Maine Coon',
                    'Sphynx',
                    'Angora',
                    'Bengal',
                    'Ragdoll',
                    'Azul Russo',
                    'Burmês',
                    'Siberiano'],
 'Eletrodomesticos': ['Geladeira',
                      'Micro ondas',
                      'Fogao',
                      'Air fryer',
                      'Liquidificador',
                      'Batedeira',
                      'Aspirador',
                      'Sanduicheira',
                      'Ferro de passar',
                      'Freezer'],
 'Moveis': ['Guarda roupa',
            'Sofa',
            'Estante',
            'Criado mudo',
            'Rack',
            'Escrivaninha',
            'Poltrona',
            'Beliche',
            'Penteadeira',
            'Buffet'],
 'Ferramentas': ['Martelo',
                 'Alicate',
                 'Chave de fenda',
                 'Furadeira',
                 'Serrote',
                 'Trena',
                 'Esquadro',
                 'Formao',
                 'Marreta',
                 'Chave inglesa'],
 'Materiais escolares': ['Caderno',
                         'Borracha',
                         'Apontador',
                         'Canetinha',
                         'Lapiseira',
                         'Grampeador',
                         'Compasso',
                         'Transferidor',
                         'Estojo',
                         'Marca texto'],
 'Partes do corpo': ['Cotovelos',
                     'Joelhos',
                     'Pulso',
                     'Tornozelo',
                     'Ombro',
                     'Queixo',
                     'Testa',
                     'Calcanhar',
                     'Panturrilha',
                     'Clavicula'],
 'Acessorios': ['Oculos',
                'Pulseira',
                'Colar',
                'Brinco',
                'Relogio de pulso',
                'Carteira',
                'Chapeu',
                'Cinto',
                'Bolsa',
                'Anel'],
 'Calcados': ['Alpargata',
              'Sandalia',
              'Chinelo',
              'Bota',
              'Sapatilha',
              'Mocassim',
              'Scarpin',
              'Tamanco',
              'Pantufa',
              'Coturno'],
 'Utensilios de cozinha': ['Panela',
                           'Frigideira',
                           'Escorredor',
                           'Concha',
                           'Espatula',
                           'Ralador',
                           'Peneira',
                           'Abridor',
                           'Assadeira',
                           'Pao duro']}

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

    if abs(len(palpite) - len(resposta)) > 1:
        return False

    if min(len(palpite), len(resposta)) < 5:
        return False

    return SequenceMatcher(None, palpite, resposta).ratio() >= 0.88


# ==================================================
# MÁSCARAS E DICAS
# ==================================================

def criar_mascara(resposta):
    return ["_" if letra.isalpha() else letra for letra in resposta]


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

        quantidade_letras = sum(letra.isalpha() for letra in resposta)
        ja_reveladas = quantidade_letras - len(escondidas)
        restantes = quantidade_letras - 1 - ja_reveladas
        quantidade = min(2, restantes)

        if quantidade <= 0:
            continue

        escolhidas = random.sample(escondidas, min(quantidade, len(escondidas)))
        for posicao in escolhidas:
            mascara[posicao] = resposta[posicao]


def mostrar_respostas(partida):
    linhas = []
    for numero, item in enumerate(partida["respostas"], start=1):
        mascara = " ".join(item["mascara"])
        if item["acertada"]:
            mascara = item["resposta"]
        linhas.append(f"{numero}. {mascara}")
    return "\n".join(linhas)


# ==================================================
# SORTEIO DO TEMA
# ==================================================

def sortear_tema(chat_id):
    usados = TEMAS_USADOS.setdefault(chat_id, set())
    disponiveis = [tema for tema in TEMAS if tema not in usados]

    if not disponiveis:
        usados.clear()
        disponiveis = list(TEMAS.keys())

    tema = random.choice(disponiveis)
    usados.add(tema)

    respostas_usadas = RESPOSTAS_USADAS.setdefault(chat_id, set())
    respostas_disponiveis = [
        resposta for resposta in TEMAS[tema]
        if normalizar(resposta) not in respostas_usadas
    ]

    if len(respostas_disponiveis) < 10:
        # Libera somente as respostas deste tema quando ele se esgotar.
        respostas_disponiveis = list(TEMAS[tema])

    respostas = random.sample(respostas_disponiveis, 10)
    for resposta in respostas:
        respostas_usadas.add(normalizar(resposta))

    return tema, respostas


# ==================================================
# PONTUAÇÃO
# ==================================================

def adicionar_pontos(chat_id, usuario, nome, pontos):
    try:
        import estado
        estado.adicionar_pontos(chat_id, usuario, nome, pontos)
    except (ImportError, AttributeError):
        logger.warning("Ranking ainda não conectado ao estado.py")


def pontos_da_rodada(dicas):
    tabela = {0: 30, 1: 20, 2: 10, 3: 5}
    return tabela.get(dicas, 5)


# ==================================================
# MONTAR E INICIAR RODADA
# ==================================================

def montar_partida(chat_id):
    tema, respostas = sortear_tema(chat_id)
    partida = {
        "tema": tema,
        "dicas": 0,
        "respostas": [],
    }

    for resposta in respostas:
        partida["respostas"].append({
            "resposta": resposta,
            "mascara": criar_mascara(resposta),
            "acertada": False,
            "acertou_por": None,
        })

    PARTIDAS[chat_id] = partida
    return partida


async def enviar_partida(update, partida, titulo="🎮 ADIVINHA!"):
    mensagem = (
        f"{titulo}\n\n"
        f"🎯 TEMA: {partida['tema'].upper()}\n\n"
        f"{mostrar_respostas(partida)}\n\n"
        "🏆 Pontuação por resposta:\n"
        "Sem dicas: 30 pontos\n"
        "1 dica: 20 pontos | 2 dicas: 10 pontos | 3 dicas: 5 pontos\n\n"
        "💡 Digite /dica para revelar letras.\n"
        "🔄 Digite pular ou /pular para trocar de tema."
    )
    await update.effective_message.reply_text(mensagem)


async def adivinha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id in PARTIDAS:
        await update.effective_message.reply_text(
            "Já existe uma partida de Adivinha em andamento! "
            "Tente descobrir as palavras ou digite pular."
        )
        return

    partida = montar_partida(chat_id)
    await enviar_partida(update, partida)


# ==================================================
# PEDIR DICA
# ==================================================

async def dica(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)

    if not partida:
        await update.effective_message.reply_text(
            "Não tem nenhuma partida acontecendo. "
            "Digite /adivinha para começar!"
        )
        return

    if partida["dicas"] >= 3:
        await update.effective_message.reply_text(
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
    await update.effective_message.reply_text(mensagem)


# ==================================================
# PULAR TEMA
# ==================================================

async def pular_tema(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id not in PARTIDAS:
        await update.effective_message.reply_text(
            "Não tem nenhuma partida acontecendo. Digite /adivinha para começar!"
        )
        return

    partida = montar_partida(chat_id)
    await enviar_partida(update, partida, titulo="🔄 TEMA PULADO!")


# ==================================================
# VERIFICAR PALPITES
# ==================================================

async def receber_palpite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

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

        if resposta_correta(palpite, item["resposta"]):
            item["acertada"] = True
            item["acertou_por"] = usuario.id

            pontos = pontos_da_rodada(partida["dicas"])
            nome = usuario.full_name

            adicionar_pontos(chat_id, usuario.id, nome, pontos)

            await update.message.reply_text(
                f"🎉 {nome} acertou!\n\n"
                f"✅ Resposta: {item['resposta']}\n"
                f"🏆 +{pontos} pontos!\n\n"
                f"📌 Progresso: "
                f"{sum(r['acertada'] for r in partida['respostas'])}/10"
            )

            if all(resposta["acertada"] for resposta in partida["respostas"]):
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

def encerrar_partida(chat_id):
    """Encerra somente a partida ativa, preservando o histórico de temas."""
    return PARTIDAS.pop(chat_id, None)


def resetar_historico(chat_id):
    TEMAS_USADOS.pop(chat_id, None)
    RESPOSTAS_USADAS.pop(chat_id, None)
    PARTIDAS.pop(chat_id, None)


# ==================================================
# REGISTRAR COMANDOS NO BOT
# ==================================================

def registrar(
    app: Application,
    registrar_comandos: bool = True,
    registrar_mensagens: bool = True,
):
    """Registra handlers.

    No MINDSHADE integrado, main.py centraliza /adivinha, /dica, /pular
    e o recebimento de palpites. Nesse caso, chame registrar(app,
    registrar_comandos=False, registrar_mensagens=False) para evitar
    comandos e handlers duplicados. Os padrões True mantêm compatibilidade
    com a execução independente deste módulo.
    """
    if registrar_comandos:
        app.add_handler(CommandHandler("adivinha", adivinha))
        app.add_handler(CommandHandler("dica", dica))
        app.add_handler(CommandHandler("pular", pular_tema))

    if registrar_mensagens:
        app.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & filters.ChatType.GROUPS,
                receber_palpite
            )
        )
