"""
Mindshade — jogo Emoji
Banco com 400 desafios únicos, distribuídos em 20 categorias.
Cada desafio tem três dicas progressivas.

Integração esperada:
    estado.adicionar_pontos(chat_id, user_id, nome, pontos)

O comando /dica não é registrado aqui para evitar conflito com
outros jogos. O main.py deve encaminhá-lo ao jogo ativo do chat.
"""

import logging
import random
import re
import unicodedata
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

DESAFIOS = [
    {
        "categoria": "Disney",
        "emoji": "❄️👸⛄🏰",
        "resposta": "Frozen",
        "aliases": [
            "Uma Aventura Congelante"
        ],
        "dicas": [
            "A história acontece em um reino gelado.",
            "Duas irmãs são as protagonistas.",
            "Uma delas tem poderes de gelo."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🦁👑🌅",
        "resposta": "O Rei Leão",
        "aliases": [
            "Rei Leão",
            "The Lion King"
        ],
        "dicas": [
            "A história acontece na savana africana.",
            "O protagonista é um leão.",
            "Simba é o personagem principal."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🌊🛶🌺🐓",
        "resposta": "Moana",
        "aliases": [],
        "dicas": [
            "A protagonista vive em uma ilha.",
            "Ela atravessa o oceano para salvar seu povo.",
            "Maui acompanha sua aventura."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🧜‍♀️🐚🌊🦀",
        "resposta": "A Pequena Sereia",
        "aliases": [
            "Ariel"
        ],
        "dicas": [
            "A história acontece no fundo do mar.",
            "A protagonista deseja viver na superfície.",
            "A personagem é Ariel."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🕌🧞‍♂️🪔🐒",
        "resposta": "Aladdin",
        "aliases": [
            "Aladim"
        ],
        "dicas": [
            "A história acontece em Agrabah.",
            "Um objeto mágico é muito importante.",
            "Um gênio sai de uma lâmpada."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "👠🎃🏰🕛",
        "resposta": "Cinderela",
        "aliases": [
            "Cinderella"
        ],
        "dicas": [
            "A protagonista sofre com a madrasta.",
            "Ela vai a um baile com ajuda mágica.",
            "Um sapatinho de cristal é perdido."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🌹🏰🦁📖",
        "resposta": "A Bela e a Fera",
        "aliases": [
            "Bela e a Fera"
        ],
        "dicas": [
            "A história envolve um castelo encantado.",
            "Uma jovem fica presa nesse castelo.",
            "Um príncipe foi transformado em uma fera."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "👸💇‍♀️🦎🏰",
        "resposta": "Enrolados",
        "aliases": [
            "Rapunzel",
            "Tangled"
        ],
        "dicas": [
            "A protagonista vive isolada em uma torre.",
            "Ela tem um cabelo muito especial.",
            "A personagem é Rapunzel."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🐘🎪🪽",
        "resposta": "Dumbo",
        "aliases": [],
        "dicas": [
            "É uma animação clássica.",
            "O protagonista trabalha em um circo.",
            "É um elefante que consegue voar."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🐻🌴🍯",
        "resposta": "Mogli",
        "aliases": [
            "Mogli: O Menino Lobo",
            "Livro da Selva"
        ],
        "dicas": [
            "A história acontece na selva.",
            "O protagonista cresce entre animais.",
            "É conhecido como menino-lobo."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🐶🐶🐶⚫",
        "resposta": "101 Dálmatas",
        "aliases": [
            "Cento e Um Dálmatas"
        ],
        "dicas": [
            "A história é sobre cachorros.",
            "Uma vilã quer capturá-los.",
            "Os cachorros têm manchas pretas."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🐀👨‍🍳🍲",
        "resposta": "Ratatouille",
        "aliases": [],
        "dicas": [
            "A história acontece em Paris.",
            "O protagonista tem talento culinário.",
            "É um rato que quer ser chef."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🎈🏠👴👦",
        "resposta": "Up Altas Aventuras",
        "aliases": [
            "Up"
        ],
        "dicas": [
            "É uma aventura emocionante.",
            "Um senhor faz uma viagem inesperada.",
            "Uma casa voa com muitos balões."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🤖🌱🚀❤️",
        "resposta": "Wall-E",
        "aliases": [
            "WALL·E"
        ],
        "dicas": [
            "A história acontece em um futuro distante.",
            "O protagonista é um robô solitário.",
            "Ele conhece uma robô chamada Eva."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🐉🏮👧⚔️",
        "resposta": "Mulan",
        "aliases": [],
        "dicas": [
            "A história tem inspiração chinesa.",
            "A protagonista entra no exército disfarçada.",
            "Ela luta para proteger sua família."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🐸👑💋🎷",
        "resposta": "A Princesa e o Sapo",
        "aliases": [
            "Tiana"
        ],
        "dicas": [
            "A história acontece em Nova Orleans.",
            "A protagonista sonha em ter seu restaurante.",
            "A princesa se chama Tiana."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🧑‍🦰🐻🏹🌲",
        "resposta": "Valente",
        "aliases": [
            "Brave",
            "Merida"
        ],
        "dicas": [
            "A protagonista é uma princesa independente.",
            "Ela gosta muito de arco e flecha.",
            "Seu nome é Merida."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🧑‍🚀👽🌺",
        "resposta": "Lilo e Stitch",
        "aliases": [
            "Lilo & Stitch",
            "Stitch"
        ],
        "dicas": [
            "A história acontece no Havaí.",
            "Uma menina adota uma criatura diferente.",
            "O personagem azul é um alienígena."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🎸💀🌼🇲🇽",
        "resposta": "Viva: A Vida é uma Festa",
        "aliases": [
            "Viva",
            "Coco"
        ],
        "dicas": [
            "A história tem relação com uma tradição mexicana.",
            "O protagonista ama música.",
            "Ele visita o mundo dos mortos."
        ]
    },
    {
        "categoria": "Disney",
        "emoji": "🦊🏹👑",
        "resposta": "Robin Hood",
        "aliases": [],
        "dicas": [
            "É uma aventura clássica.",
            "O protagonista ajuda os mais pobres.",
            "Na versão da Disney, ele é uma raposa."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🚢🧊💔🌊",
        "resposta": "Titanic",
        "aliases": [],
        "dicas": [
            "É um romance com uma tragédia histórica.",
            "A história acontece em um navio.",
            "Jack e Rose são os protagonistas."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🦖🏝️🚙🧬",
        "resposta": "Jurassic Park",
        "aliases": [
            "Parque dos Dinossauros"
        ],
        "dicas": [
            "Uma ilha vira atração turística.",
            "A ciência permite algo extraordinário.",
            "Os dinossauros voltam à vida."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧙‍♂️⚡🦉🏰",
        "resposta": "Harry Potter",
        "aliases": [],
        "dicas": [
            "O protagonista descobre um mundo escondido.",
            "Ele estuda em uma escola especial.",
            "Seu sinal mais conhecido fica na testa."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "💙🌳🏹🌌",
        "resposta": "Avatar",
        "aliases": [],
        "dicas": [
            "A história acontece em outro mundo.",
            "Os habitantes têm aparência azul.",
            "O planeta se chama Pandora."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "👠💖👱‍♀️🏡",
        "resposta": "Barbie",
        "aliases": [
            "Barbie: O Filme"
        ],
        "dicas": [
            "A protagonista vive em um mundo cor-de-rosa.",
            "Ela começa a questionar sua realidade.",
            "Ken também está na história."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧑‍🚀🌕🚀🪐",
        "resposta": "Interestelar",
        "aliases": [
            "Interstellar"
        ],
        "dicas": [
            "A humanidade enfrenta um problema na Terra.",
            "Uma missão espacial procura outro lar.",
            "A história envolve espaço e tempo."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🕶️💊💻🟩",
        "resposta": "Matrix",
        "aliases": [
            "The Matrix"
        ],
        "dicas": [
            "A realidade não é o que parece.",
            "O protagonista descobre uma simulação.",
            "O personagem principal é Neo."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "👠👗📰🏙️",
        "resposta": "O Diabo Veste Prada",
        "aliases": [
            "The Devil Wears Prada"
        ],
        "dicas": [
            "A história acontece no mundo da moda.",
            "Uma jovem trabalha em uma revista.",
            "Sua chefe é Miranda Priestly."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧑‍🚀👽🚲🌕",
        "resposta": "E.T. O Extraterrestre",
        "aliases": [
            "ET"
        ],
        "dicas": [
            "Um ser de outro planeta chega à Terra.",
            "Uma criança faz amizade com ele.",
            "Ele quer voltar para casa."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧛‍♂️🩸🌙💍",
        "resposta": "Crepúsculo",
        "aliases": [
            "Twilight"
        ],
        "dicas": [
            "É uma saga romântica sobrenatural.",
            "Uma jovem se apaixona por alguém diferente.",
            "Edward e Bella são protagonistas."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧑‍⚖️👩‍💼💗",
        "resposta": "Legalmente Loira",
        "aliases": [
            "Legally Blonde"
        ],
        "dicas": [
            "A protagonista é muito determinada.",
            "Ela entra em uma faculdade de Direito.",
            "Seu cachorro se chama Bruiser."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🎤💃👠🎬",
        "resposta": "Mamma Mia!",
        "aliases": [
            "Mamma Mia"
        ],
        "dicas": [
            "É um musical.",
            "A história envolve uma festa de casamento.",
            "As músicas são do grupo ABBA."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧠😊😢😡",
        "resposta": "Divertida Mente",
        "aliases": [
            "Inside Out"
        ],
        "dicas": [
            "A história acontece dentro da mente de uma menina.",
            "Os personagens representam sentimentos.",
            "Alegria e Tristeza são protagonistas."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🏐🏝️🧔",
        "resposta": "O Náufrago",
        "aliases": [
            "Cast Away"
        ],
        "dicas": [
            "Um homem fica isolado longe da civilização.",
            "Ele precisa aprender a sobreviver sozinho.",
            "Seu companheiro é uma bola chamada Wilson."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "👨‍👩‍👧‍👦🦸‍♂️🦸‍♀️",
        "resposta": "Os Incríveis",
        "aliases": [
            "The Incredibles"
        ],
        "dicas": [
            "É uma animação sobre uma família.",
            "Todos têm habilidades especiais.",
            "Eles são super-heróis."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧟‍♀️🏫💃🖤",
        "resposta": "A Noiva-Cadáver",
        "aliases": [
            "Corpse Bride"
        ],
        "dicas": [
            "É uma animação com clima sombrio.",
            "Um casamento inesperado acontece.",
            "A noiva é uma personagem morta-viva."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🦈🌊🚤😱",
        "resposta": "Tubarão",
        "aliases": [
            "Jaws"
        ],
        "dicas": [
            "É um clássico do suspense.",
            "Uma praia passa a ser perigosa.",
            "O perigo vem do mar."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "👻🚫🚐",
        "resposta": "Os Caça-Fantasmas",
        "aliases": [
            "Ghostbusters"
        ],
        "dicas": [
            "Um grupo investiga fenômenos sobrenaturais.",
            "Eles usam equipamentos especiais.",
            "O grupo captura fantasmas."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🦍🏙️🗽",
        "resposta": "King Kong",
        "aliases": [],
        "dicas": [
            "É uma história de aventura.",
            "Uma criatura gigante chega à cidade.",
            "O protagonista é um gorila enorme."
        ]
    },
    {
        "categoria": "Filmes internacionais",
        "emoji": "🧙‍♀️🧹🐒💚",
        "resposta": "O Mágico de Oz",
        "aliases": [
            "The Wizard of Oz"
        ],
        "dicas": [
            "Uma menina vai parar em um mundo mágico.",
            "Ela encontra companheiros pelo caminho.",
            "Existe uma estrada de tijolos amarelos."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👩‍👦😂🏠🇧🇷",
        "resposta": "Minha Mãe é uma Peça",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "A personagem principal é uma mãe engraçada.",
            "Dona Hermínia é a protagonista."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🚔🔫🏙️🇧🇷",
        "resposta": "Tropa de Elite",
        "aliases": [],
        "dicas": [
            "É um filme sobre segurança pública.",
            "A história envolve uma unidade policial especial.",
            "Capitão Nascimento é o personagem mais conhecido."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "💰😂💍🇧🇷",
        "resposta": "Até que a Sorte nos Separe",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "Um casal ganha muito dinheiro.",
            "O protagonista perde a fortuna."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👦🏜️🚂🇧🇷",
        "resposta": "O Auto da Compadecida",
        "aliases": [],
        "dicas": [
            "É uma comédia ambientada no Nordeste.",
            "Dois amigos vivem muitas confusões.",
            "João Grilo e Chicó são protagonistas."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👮‍♂️🚔🌆🇧🇷",
        "resposta": "Carandiru",
        "aliases": [],
        "dicas": [
            "É um drama brasileiro.",
            "A história se passa em um presídio.",
            "É inspirado em relatos reais."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🏘️🔫📸🇧🇷",
        "resposta": "Cidade de Deus",
        "aliases": [],
        "dicas": [
            "É um filme brasileiro muito conhecido.",
            "Acompanha jovens de uma comunidade.",
            "O cenário é no Rio de Janeiro."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👩‍❤️‍👨💍😂🇧🇷",
        "resposta": "Qualquer Gato Vira-Lata",
        "aliases": [],
        "dicas": [
            "É uma comédia romântica brasileira.",
            "A história envolve relacionamentos.",
            "A protagonista tenta entender o comportamento masculino."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👩‍👧‍👦😂🏖️",
        "resposta": "Minha Vida em Marte",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "A protagonista enfrenta problemas no relacionamento.",
            "Mônica Martelli está no elenco."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👨‍👩‍👧‍👦🏖️😂",
        "resposta": "Os Farofeiros",
        "aliases": [],
        "dicas": [
            "É uma comédia sobre uma viagem.",
            "Um grupo de colegas vai passar férias junto.",
            "A viagem acaba em confusão."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👩‍💼💰😂🇧🇷",
        "resposta": "De Pernas pro Ar",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "A protagonista muda de carreira.",
            "A história envolve negócios e produtos adultos."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🎤🎸❤️🇧🇷",
        "resposta": "Cazuza: O Tempo Não Para",
        "aliases": [
            "Cazuza O Tempo Não Para"
        ],
        "dicas": [
            "É um filme biográfico.",
            "Conta a vida de um cantor brasileiro.",
            "O artista fez parte do Barão Vermelho."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🎭👨‍👩‍👧‍👦😂",
        "resposta": "Os Normais",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "A história acompanha um casal.",
            "Rui e Vani são os personagens principais."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🏫👦📚🇧🇷",
        "resposta": "Hoje Eu Quero Voltar Sozinho",
        "aliases": [],
        "dicas": [
            "É um drama adolescente brasileiro.",
            "A história envolve amizade e descobertas.",
            "O protagonista é um estudante com deficiência visual."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🏖️🌊👨‍👩‍👧‍👦",
        "resposta": "SOS Mulheres ao Mar",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "A história acontece em um cruzeiro.",
            "A protagonista embarca para reconquistar o ex."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🎄👨‍👩‍👧‍👦😂",
        "resposta": "Tudo Bem no Natal que Vem",
        "aliases": [],
        "dicas": [
            "É uma comédia brasileira.",
            "A história envolve o Natal.",
            "O protagonista vive repetidamente a mesma data."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🎤🎶💔🇧🇷",
        "resposta": "Elis",
        "aliases": [],
        "dicas": [
            "É um filme biográfico.",
            "Conta a vida de uma cantora brasileira.",
            "A artista era conhecida como Pimentinha."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🧑‍🎤🎸🇧🇷",
        "resposta": "Somos Tão Jovens",
        "aliases": [],
        "dicas": [
            "É um filme biográfico.",
            "A história acompanha um músico brasileiro.",
            "O protagonista é Renato Russo."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "👩‍👧‍👦🏠🇧🇷",
        "resposta": "Que Horas Ela Volta?",
        "aliases": [],
        "dicas": [
            "É um drama brasileiro.",
            "A história envolve uma trabalhadora doméstica.",
            "A personagem principal é Val."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🎤🎸🏍️🇧🇷",
        "resposta": "Minha Fama de Mau",
        "aliases": [],
        "dicas": [
            "É um filme biográfico musical.",
            "A história acompanha a Jovem Guarda.",
            "O protagonista é Erasmo Carlos."
        ]
    },
    {
        "categoria": "Filmes brasileiros",
        "emoji": "🧑‍⚖️📚🇧🇷",
        "resposta": "O Que É Isso, Companheiro?",
        "aliases": [],
        "dicas": [
            "É um drama político brasileiro.",
            "A história se passa durante a ditadura militar.",
            "A trama envolve o sequestro de um embaixador."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧽🍍🌊🦀",
        "resposta": "Bob Esponja",
        "aliases": [
            "Bob Esponja Calça Quadrada"
        ],
        "dicas": [
            "A história acontece no fundo do mar.",
            "O protagonista trabalha em um restaurante.",
            "Ele mora em um abacaxi."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐱🐭🧀",
        "resposta": "Tom e Jerry",
        "aliases": [],
        "dicas": [
            "É um desenho de perseguição.",
            "Um gato tenta capturar outro personagem.",
            "O outro personagem é um ratinho."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐶🔎🚐🍪",
        "resposta": "Scooby-Doo",
        "aliases": [],
        "dicas": [
            "Um grupo resolve mistérios.",
            "Eles viajam em uma van.",
            "O cachorro adora biscoitos."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐦🌳🔨😂",
        "resposta": "Pica-Pau",
        "aliases": [],
        "dicas": [
            "É um personagem muito bagunceiro.",
            "Ele faz barulho com o bico.",
            "Seu cabelo é vermelho."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "👨‍👩‍👧‍👦🍩🏠",
        "resposta": "Os Simpsons",
        "aliases": [],
        "dicas": [
            "É uma família de desenho animado.",
            "A família vive em Springfield.",
            "Homer adora rosquinhas."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "👧🦸‍♀️💥",
        "resposta": "As Meninas Superpoderosas",
        "aliases": [],
        "dicas": [
            "São três meninas com poderes.",
            "Elas protegem Townsville.",
            "Florzinha, Lindinha e Docinho."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧒🐕🏚️👻",
        "resposta": "Coragem, o Cão Covarde",
        "aliases": [
            "Coragem o Cao Covarde"
        ],
        "dicas": [
            "É um desenho de suspense e comédia.",
            "O protagonista vive em uma fazenda.",
            "É um cachorro muito medroso."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧑‍🦱🧢🧽",
        "resposta": "Phineas e Ferb",
        "aliases": [],
        "dicas": [
            "São irmãos durante as férias.",
            "Eles inventam projetos enormes.",
            "A irmã deles tenta contar tudo para a mãe."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐻🐼🐻‍❄️🏙️",
        "resposta": "Ursos sem Curso",
        "aliases": [
            "We Bare Bears"
        ],
        "dicas": [
            "São três irmãos.",
            "Eles vivem aventuras na cidade.",
            "Os personagens são ursos."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🦇🧒🦸‍♂️",
        "resposta": "Ben 10",
        "aliases": [],
        "dicas": [
            "É um menino com poderes especiais.",
            "Usa um relógio alienígena.",
            "O aparelho se chama Omnitrix."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐼🥋🐯🐍",
        "resposta": "Kung Fu Panda",
        "aliases": [],
        "dicas": [
            "É uma animação de artes marciais.",
            "O protagonista sonha em ser guerreiro.",
            "Ele é um panda chamado Po."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧑‍🚀🌌🤖",
        "resposta": "Os Jetsons",
        "aliases": [
            "The Jetsons"
        ],
        "dicas": [
            "É um desenho clássico de ficção científica.",
            "A família vive em um futuro cheio de tecnologia.",
            "George Jetson é o pai da família."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐢🥷🍕",
        "resposta": "As Tartarugas Ninja",
        "aliases": [],
        "dicas": [
            "São quatro irmãos mutantes.",
            "Eles vivem nos esgotos de Nova York.",
            "Adoram pizza e artes marciais."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧒🧪👓",
        "resposta": "O Laboratório de Dexter",
        "aliases": [
            "Dexter"
        ],
        "dicas": [
            "É um desenho sobre ciência.",
            "Um menino esconde um laboratório.",
            "A irmã dele atrapalha seus experimentos."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧒🧑‍🚀🌌",
        "resposta": "O Incrível Mundo de Gumball",
        "aliases": [
            "Gumball"
        ],
        "dicas": [
            "A história acontece em uma cidade fictícia.",
            "A família tem animais de várias espécies.",
            "O protagonista é um gato azul."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🦊🐰🚓",
        "resposta": "Zootopia",
        "aliases": [],
        "dicas": [
            "A história acontece em uma cidade de animais.",
            "Uma coelha trabalha na polícia.",
            "Judy Hopps e Nick Wilde resolvem um caso."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐉👦⚔️",
        "resposta": "Como Treinar o Seu Dragão",
        "aliases": [],
        "dicas": [
            "A história envolve vikings.",
            "Um jovem faz amizade com uma criatura voadora.",
            "O dragão se chama Banguela."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧒👻🏚️",
        "resposta": "Danny Phantom",
        "aliases": [],
        "dicas": [
            "O protagonista é um adolescente.",
            "Ele ganha poderes sobrenaturais.",
            "Consegue atravessar paredes e ficar invisível."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🐸🎒🌳",
        "resposta": "Apenas um Show",
        "aliases": [
            "Regular Show"
        ],
        "dicas": [
            "Dois amigos trabalham em um parque.",
            "As tarefas simples viram aventuras absurdas.",
            "Os protagonistas são um gaio-azul e um guaxinim."
        ]
    },
    {
        "categoria": "Desenhos animados",
        "emoji": "🧑‍🚀🤖🌌",
        "resposta": "Futurama",
        "aliases": [],
        "dicas": [
            "É uma animação de ficção científica.",
            "A história se passa no futuro.",
            "O protagonista acorda no ano 3000."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐸👑💚",
        "resposta": "Shrek",
        "aliases": [],
        "dicas": [
            "É um personagem de animação.",
            "Ele vive em um pântano.",
            "É um ogro verde."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐰🥕🎩",
        "resposta": "Pernalonga",
        "aliases": [
            "Bugs Bunny"
        ],
        "dicas": [
            "É um personagem de desenho antigo.",
            "Costuma fazer piadas com os outros.",
            "Adora cenouras."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🦆💰🧢",
        "resposta": "Tio Patinhas",
        "aliases": [],
        "dicas": [
            "É um personagem muito rico.",
            "É tio de três patinhos.",
            "Adora seu dinheiro."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐭🩳👟",
        "resposta": "Mickey Mouse",
        "aliases": [
            "Mickey"
        ],
        "dicas": [
            "É um personagem clássico.",
            "É muito amigo do Pato Donald.",
            "É um ratinho famoso."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐱🍝🛋️",
        "resposta": "Garfield",
        "aliases": [],
        "dicas": [
            "É um personagem de tirinhas e desenhos.",
            "É preguiçoso e sarcástico.",
            "Adora lasanha."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧸🍯🐝",
        "resposta": "Ursinho Pooh",
        "aliases": [
            "Pooh"
        ],
        "dicas": [
            "Vive em uma floresta com amigos.",
            "É muito querido por crianças.",
            "Adora mel."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐉👦⚔️",
        "resposta": "Banguela",
        "aliases": [
            "Toothless"
        ],
        "dicas": [
            "É uma criatura de uma animação famosa.",
            "Faz amizade com um jovem viking.",
            "É um dragão Fúria da Noite."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧑‍🦰🧜‍♀️🐚",
        "resposta": "Ariel",
        "aliases": [],
        "dicas": [
            "É uma princesa da Disney.",
            "Vive no fundo do mar.",
            "É uma sereia ruiva."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "👸❄️☃️",
        "resposta": "Elsa",
        "aliases": [],
        "dicas": [
            "É uma princesa da Disney.",
            "Tem uma irmã chamada Anna.",
            "Controla gelo e neve."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "👸🌸🐯",
        "resposta": "Jasmine",
        "aliases": [],
        "dicas": [
            "É uma princesa da Disney.",
            "Vive em Agrabah.",
            "É a princesa de Aladdin."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐿️🎤🎶",
        "resposta": "Alvin",
        "aliases": [
            "Alvin e os Esquilos"
        ],
        "dicas": [
            "É um personagem musical.",
            "Faz parte de um trio de esquilos.",
            "É o esquilo de boné vermelho."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐱🎀",
        "resposta": "Hello Kitty",
        "aliases": [],
        "dicas": [
            "É uma personagem japonesa.",
            "É muito associada a laços e fofura.",
            "É uma gatinha branca."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧙‍♂️🪄🧔",
        "resposta": "Dumbledore",
        "aliases": [
            "Alvo Dumbledore"
        ],
        "dicas": [
            "É um personagem de uma saga de fantasia.",
            "É diretor de uma escola de magia.",
            "Seu nome completo inclui Alvo."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧛‍♂️🖤🌙",
        "resposta": "Drácula",
        "aliases": [
            "Conde Drácula"
        ],
        "dicas": [
            "É um personagem clássico de terror.",
            "É associado a castelos e morcegos.",
            "É um vampiro."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧞‍♂️🪔💙",
        "resposta": "Gênio",
        "aliases": [
            "Gênio do Aladdin"
        ],
        "dicas": [
            "É um personagem mágico.",
            "Fica preso em um objeto.",
            "Sai de uma lâmpada em Aladdin."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧑‍🚀🐧🌌",
        "resposta": "Buzz Lightyear",
        "aliases": [
            "Buzz"
        ],
        "dicas": [
            "É um personagem de animação.",
            "É um brinquedo espacial.",
            "Seu bordão é 'Ao infinito e além!'."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🤠🐴⭐",
        "resposta": "Woody",
        "aliases": [],
        "dicas": [
            "É um personagem de animação.",
            "É um brinquedo cowboy.",
            "É o xerife de Toy Story."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🐻🎩🍫",
        "resposta": "Paddington",
        "aliases": [
            "Urso Paddington"
        ],
        "dicas": [
            "É um personagem literário e cinematográfico.",
            "Vem do Peru e adora sanduíches.",
            "É um urso que usa chapéu azul."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "🧑‍🦰🪓🧔",
        "resposta": "Thor",
        "aliases": [],
        "dicas": [
            "É um personagem da Marvel.",
            "Tem ligação com a mitologia nórdica.",
            "Seu martelo é Mjölnir."
        ]
    },
    {
        "categoria": "Personagens",
        "emoji": "👩‍🦰🏹🕷️",
        "resposta": "Viúva Negra",
        "aliases": [
            "Black Widow"
        ],
        "dicas": [
            "É uma heroína da Marvel.",
            "É uma espiã habilidosa.",
            "Seu nome verdadeiro é Natasha Romanoff."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🕷️🕸️🏙️",
        "resposta": "Homem-Aranha",
        "aliases": [
            "Spider-Man"
        ],
        "dicas": [
            "É um herói que protege uma grande cidade.",
            "Consegue escalar paredes.",
            "Foi picado por uma aranha."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🦇🌃🖤",
        "resposta": "Batman",
        "aliases": [
            "Homem-Morcego"
        ],
        "dicas": [
            "Ele não tem superpoderes.",
            "Combate o crime em Gotham.",
            "Seu símbolo é um morcego."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🛡️⭐🇺🇸",
        "resposta": "Capitão América",
        "aliases": [],
        "dicas": [
            "É um herói da Marvel.",
            "Usa um escudo muito resistente.",
            "Seu uniforme tem as cores da bandeira americana."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "💚💪😡",
        "resposta": "Hulk",
        "aliases": [
            "O Incrível Hulk"
        ],
        "dicas": [
            "É um herói da Marvel.",
            "Fica mais forte quando sente raiva.",
            "Sua pele fica verde."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🧬🟡🦸‍♂️",
        "resposta": "Wolverine",
        "aliases": [
            "Logan"
        ],
        "dicas": [
            "É um herói dos X-Men.",
            "Tem garras retráteis e fator de cura.",
            "Seu nome também é Logan."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🦸‍♀️⭐🛡️",
        "resposta": "Mulher-Maravilha",
        "aliases": [
            "Wonder Woman"
        ],
        "dicas": [
            "É uma heroína da DC.",
            "Vem de uma ilha de guerreiras.",
            "Seu laço é mágico."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🦸‍♂️☀️🦅",
        "resposta": "Superman",
        "aliases": [
            "Super-Homem"
        ],
        "dicas": [
            "É um herói da DC.",
            "Veio de outro planeta.",
            "Seu símbolo é um escudo com a letra S."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🤖❤️⚙️",
        "resposta": "Homem de Ferro",
        "aliases": [
            "Iron Man",
            "Tony Stark"
        ],
        "dicas": [
            "É um herói da Marvel.",
            "É um inventor muito rico.",
            "Usa uma armadura tecnológica."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🐆👑🌍",
        "resposta": "Pantera Negra",
        "aliases": [
            "Black Panther"
        ],
        "dicas": [
            "É um herói de Wakanda.",
            "Seu traje é inspirado em um felino.",
            "O personagem é T'Challa."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🏹🎯🟣",
        "resposta": "Gavião Arqueiro",
        "aliases": [
            "Hawkeye"
        ],
        "dicas": [
            "É um herói dos Vingadores.",
            "Não tem superpoderes.",
            "Usa arco e flecha."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🐜🦸‍♂️🔬",
        "resposta": "Homem-Formiga",
        "aliases": [
            "Ant-Man"
        ],
        "dicas": [
            "É um herói da Marvel.",
            "Usa uma tecnologia especial.",
            "Consegue diminuir de tamanho."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🐝🦸‍♀️⚡",
        "resposta": "Vespa",
        "aliases": [
            "Wasp"
        ],
        "dicas": [
            "É uma heroína da Marvel.",
            "Trabalha com o Homem-Formiga.",
            "Consegue voar e diminuir de tamanho."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🌊🔱👑",
        "resposta": "Aquaman",
        "aliases": [],
        "dicas": [
            "É um herói da DC.",
            "Tem ligação com os oceanos.",
            "É rei de Atlântida."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "⚡🟥🏃",
        "resposta": "Flash",
        "aliases": [],
        "dicas": [
            "É um herói da DC.",
            "Sua habilidade é velocidade extrema.",
            "É conhecido como o homem mais rápido."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🟢💍🌌",
        "resposta": "Lanterna Verde",
        "aliases": [],
        "dicas": [
            "É um herói da DC.",
            "Usa um anel poderoso.",
            "Seu anel cria construções de energia."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🦇🃏🤡",
        "resposta": "Coringa",
        "aliases": [
            "Joker"
        ],
        "dicas": [
            "É um vilão famoso da DC.",
            "É inimigo do Batman.",
            "Tem aparência de palhaço."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🧤💎🟣",
        "resposta": "Thanos",
        "aliases": [],
        "dicas": [
            "É um vilão da Marvel.",
            "Procura pedras muito poderosas.",
            "Usa uma manopla com seis joias."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🕸️🖤🧑",
        "resposta": "Venom",
        "aliases": [],
        "dicas": [
            "É um personagem da Marvel.",
            "Tem ligação com um simbionte alienígena.",
            "É preto e tem uma língua enorme."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🧑‍🦯🟥🥋",
        "resposta": "Demolidor",
        "aliases": [
            "Daredevil"
        ],
        "dicas": [
            "É um herói da Marvel.",
            "É advogado durante o dia.",
            "É cego e tem sentidos extraordinários."
        ]
    },
    {
        "categoria": "Super-heróis",
        "emoji": "🦸‍♀️✨🧠",
        "resposta": "Jean Grey",
        "aliases": [
            "Fênix"
        ],
        "dicas": [
            "É uma mutante dos X-Men.",
            "Tem poderes telepáticos e telecinéticos.",
            "Sua forma mais poderosa é a Fênix."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧇👧🚲👾",
        "resposta": "Stranger Things",
        "aliases": [],
        "dicas": [
            "A história se passa nos anos 1980.",
            "Um grupo de amigos enfrenta fenômenos sobrenaturais.",
            "Uma menina chamada Eleven tem poderes."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🖤👧🕷️🏫",
        "resposta": "Wandinha",
        "aliases": [
            "Wednesday"
        ],
        "dicas": [
            "A protagonista faz parte da família Addams.",
            "Ela estuda em uma escola diferente.",
            "Seu nome original é Wednesday."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "💰🎭🔴🏦",
        "resposta": "La Casa de Papel",
        "aliases": [],
        "dicas": [
            "Um grupo planeja um grande roubo.",
            "Os participantes usam macacões vermelhos.",
            "O líder é conhecido como Professor."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧟‍♂️🚶‍♂️🏚️",
        "resposta": "The Walking Dead",
        "aliases": [],
        "dicas": [
            "É uma série de sobrevivência.",
            "O mundo foi tomado por criaturas perigosas.",
            "Os inimigos são zumbis."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧪👨‍🔬💊",
        "resposta": "Breaking Bad",
        "aliases": [],
        "dicas": [
            "Um professor enfrenta uma doença grave.",
            "Ele começa a fabricar uma droga ilegal.",
            "O protagonista é Walter White."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "👑🐉⚔️",
        "resposta": "Game of Thrones",
        "aliases": [],
        "dicas": [
            "É uma série de fantasia medieval.",
            "Famílias disputam o poder de um reino.",
            "Dragões e o Trono de Ferro são importantes."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "☕👫🛋️",
        "resposta": "Friends",
        "aliases": [],
        "dicas": [
            "É uma sitcom muito famosa.",
            "Um grupo de amigos vive em Nova York.",
            "Eles frequentam o Central Perk."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🏢📄😂",
        "resposta": "The Office",
        "aliases": [],
        "dicas": [
            "É uma comédia em formato de falso documentário.",
            "A história acontece em um escritório.",
            "Michael Scott é o chefe."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🩺🏥👨‍⚕️",
        "resposta": "Grey's Anatomy",
        "aliases": [],
        "dicas": [
            "É um drama médico.",
            "A história acontece em um hospital.",
            "Meredith Grey é a protagonista."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧟‍♀️🧛‍♂️🏫",
        "resposta": "The Vampire Diaries",
        "aliases": [],
        "dicas": [
            "A história envolve vampiros e romance.",
            "Acontece em Mystic Falls.",
            "Elena, Damon e Stefan são personagens centrais."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧟‍♀️🧬🏚️",
        "resposta": "The Last of Us",
        "aliases": [],
        "dicas": [
            "É uma série pós-apocalíptica.",
            "Um homem acompanha uma adolescente em uma viagem.",
            "A ameaça envolve um fungo."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "👑🇬🇧💍",
        "resposta": "The Crown",
        "aliases": [],
        "dicas": [
            "É uma série histórica.",
            "Acompanha a família real britânica.",
            "A rainha Elizabeth II é central."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🕵️‍♂️🔍🇬🇧",
        "resposta": "Sherlock",
        "aliases": [],
        "dicas": [
            "É uma série de investigação.",
            "O protagonista é um detetive brilhante.",
            "Seu parceiro é John Watson."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧑‍⚖️💼🏙️",
        "resposta": "Suits",
        "aliases": [],
        "dicas": [
            "A história acontece em um escritório de advocacia.",
            "Um jovem trabalha sem ter diploma de Direito.",
            "Harvey Specter é um dos protagonistas."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "👽🛸🧑‍🚀",
        "resposta": "Arquivo X",
        "aliases": [
            "The X-Files"
        ],
        "dicas": [
            "É uma série de mistério e ficção científica.",
            "Dois agentes investigam casos estranhos.",
            "Mulder e Scully são os protagonistas."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧑‍🍳🍽️🔥",
        "resposta": "The Bear",
        "aliases": [],
        "dicas": [
            "A história acontece em uma cozinha profissional.",
            "O protagonista herda um restaurante.",
            "Carmy tenta transformar o negócio da família."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "👮‍♀️🚓🏙️",
        "resposta": "Brooklyn Nine-Nine",
        "aliases": [],
        "dicas": [
            "É uma comédia policial.",
            "A história acontece em uma delegacia de Nova York.",
            "Jake Peralta é um detetive brincalhão."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "🧑‍🚀🪐🧠",
        "resposta": "Black Mirror",
        "aliases": [],
        "dicas": [
            "É uma série antológica.",
            "Cada episódio conta uma história diferente.",
            "Explora consequências da tecnologia."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "👨‍👩‍👧‍👦🏡🧛",
        "resposta": "Família Addams",
        "aliases": [
            "The Addams Family"
        ],
        "dicas": [
            "É uma família excêntrica.",
            "Tem humor sombrio e personagens peculiares.",
            "Mortícia e Gomez fazem parte dela."
        ]
    },
    {
        "categoria": "Séries",
        "emoji": "👨‍👩‍👧‍👦🧟🏘️",
        "resposta": "The Walking Dead: Dead City",
        "aliases": [
            "Dead City"
        ],
        "dicas": [
            "É um derivado de uma série de zumbis.",
            "A história acompanha Maggie e Negan.",
            "A aventura acontece em Manhattan."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤👑🐝",
        "resposta": "Beyoncé",
        "aliases": [],
        "dicas": [
            "É uma cantora internacional.",
            "Já fez parte de um grupo feminino.",
            "É conhecida como Queen B."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🕺🧤🌙",
        "resposta": "Michael Jackson",
        "aliases": [],
        "dicas": [
            "Foi um dos artistas mais famosos da música pop.",
            "Era conhecido por suas coreografias.",
            "É chamado de Rei do Pop."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤💜🦋🇧🇷",
        "resposta": "Anitta",
        "aliases": [],
        "dicas": [
            "É uma cantora brasileira.",
            "Já lançou músicas em vários idiomas.",
            "Um de seus sucessos é Envolver."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🎸💔🇧🇷",
        "resposta": "Luan Santana",
        "aliases": [],
        "dicas": [
            "É um cantor brasileiro.",
            "É conhecido pelo sertanejo.",
            "Um de seus sucessos é Meteoro."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🧣💗",
        "resposta": "Taylor Swift",
        "aliases": [],
        "dicas": [
            "É uma cantora e compositora internacional.",
            "Tem fãs conhecidos como Swifties.",
            "Lançou álbuns como 1989 e Midnights."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🖤🌹",
        "resposta": "Lana Del Rey",
        "aliases": [],
        "dicas": [
            "É uma cantora norte-americana.",
            "Seu estilo mistura pop alternativo e melancolia.",
            "Cantou Video Games e Summertime Sadness."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🕺💜",
        "resposta": "Justin Bieber",
        "aliases": [],
        "dicas": [
            "É um cantor canadense.",
            "Ficou famoso ainda adolescente.",
            "Cantou Baby e Sorry."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🎸🇬🇧",
        "resposta": "Harry Styles",
        "aliases": [],
        "dicas": [
            "É um cantor britânico.",
            "Fez parte de uma boy band.",
            "Depois seguiu carreira solo."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤💔🇬🇧",
        "resposta": "Adele",
        "aliases": [],
        "dicas": [
            "É uma cantora britânica.",
            "É conhecida por baladas emocionantes.",
            "Cantou Someone Like You."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🌈🇧🇷",
        "resposta": "Pabllo Vittar",
        "aliases": [],
        "dicas": [
            "É uma artista brasileira.",
            "É conhecida por músicas pop e drag.",
            "Cantou K.O. e Amor de Que."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🧢🇧🇷",
        "resposta": "Jão",
        "aliases": [],
        "dicas": [
            "É um cantor brasileiro.",
            "Tem músicas pop com letras confessionais.",
            "Cantou Idiota e Me Lambe."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤💃🇧🇷",
        "resposta": "Luísa Sonza",
        "aliases": [],
        "dicas": [
            "É uma cantora brasileira.",
            "Começou publicando vídeos na internet.",
            "Lançou o álbum Escândalo Íntimo."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🧔🇧🇷",
        "resposta": "Zé Neto",
        "aliases": [
            "Zé Neto e Cristiano"
        ],
        "dicas": [
            "É um cantor sertanejo brasileiro.",
            "Forma dupla com Cristiano.",
            "A dupla canta Largado às Traças."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🎸🇧🇷",
        "resposta": "Marília Mendonça",
        "aliases": [],
        "dicas": [
            "Foi uma cantora brasileira.",
            "Era conhecida como Rainha da Sofrência.",
            "Cantou Infiel e Todo Mundo Vai Sofrer."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🌟🇧🇷",
        "resposta": "Ivete Sangalo",
        "aliases": [],
        "dicas": [
            "É uma cantora brasileira.",
            "É muito associada ao carnaval da Bahia.",
            "Cantou Festa e Sorte Grande."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🕶️🇧🇷",
        "resposta": "Seu Jorge",
        "aliases": [],
        "dicas": [
            "É um cantor e ator brasileiro.",
            "Tem voz grave e estilo marcante.",
            "Cantou Burguesinha."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🎹🇧🇷",
        "resposta": "Elton John",
        "aliases": [],
        "dicas": [
            "É um cantor e pianista britânico.",
            "Usa figurinos extravagantes.",
            "Cantou Rocket Man e Your Song."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤💋🇺🇸",
        "resposta": "Madonna",
        "aliases": [],
        "dicas": [
            "É uma cantora norte-americana.",
            "É conhecida como Rainha do Pop.",
            "Cantou Like a Prayer."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🕺🇵🇷",
        "resposta": "Bad Bunny",
        "aliases": [],
        "dicas": [
            "É um cantor porto-riquenho.",
            "É um dos nomes do reggaeton e trap latino.",
            "Cantou Tití Me Preguntó."
        ]
    },
    {
        "categoria": "Cantores e artistas",
        "emoji": "🎤🎸🇨🇴",
        "resposta": "Shakira",
        "aliases": [],
        "dicas": [
            "É uma cantora colombiana.",
            "É conhecida por dançar e cantar em espanhol e inglês.",
            "Cantou Hips Don't Lie."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "☔💜🎤",
        "resposta": "Umbrella",
        "aliases": [
            "Rihanna"
        ],
        "dicas": [
            "É uma música internacional.",
            "A letra fala sobre estar junto nos momentos difíceis.",
            "É um sucesso de Rihanna."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🕺🌙🎶",
        "resposta": "Dancing in the Moonlight",
        "aliases": [],
        "dicas": [
            "É uma música conhecida em várias versões.",
            "O título fala de uma dança.",
            "A dança acontece sob a luz da lua."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "💔🧊🎤",
        "resposta": "Cold Heart",
        "aliases": [],
        "dicas": [
            "É uma colaboração musical.",
            "Tem Elton John e Dua Lipa.",
            "O título fala de um coração frio."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌧️🎤💔",
        "resposta": "Set Fire to the Rain",
        "aliases": [],
        "dicas": [
            "É uma música internacional.",
            "Foi um grande sucesso de uma cantora britânica.",
            "É de Adele."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🧛‍♀️🩸🎶",
        "resposta": "Bad Romance",
        "aliases": [],
        "dicas": [
            "É uma música pop dançante.",
            "Foi um grande sucesso de Lady Gaga.",
            "O título fala de um romance ruim."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "💃🪩🎶",
        "resposta": "Levitating",
        "aliases": [],
        "dicas": [
            "É uma música pop dançante.",
            "Foi lançada por Dua Lipa.",
            "O título sugere flutuar."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌻🎤💛",
        "resposta": "Sunflower",
        "aliases": [],
        "dicas": [
            "É uma música internacional.",
            "Faz parte da trilha de Homem-Aranha no Aranhaverso.",
            "É de Post Malone e Swae Lee."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🧊👶🎤",
        "resposta": "Baby",
        "aliases": [],
        "dicas": [
            "É uma música pop muito conhecida.",
            "Foi um dos primeiros grandes sucessos de um cantor canadense.",
            "É de Justin Bieber."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌊👑🎤",
        "resposta": "Watermelon Sugar",
        "aliases": [],
        "dicas": [
            "É uma música pop.",
            "Foi lançada por Harry Styles.",
            "O título mistura uma fruta e açúcar."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🪩🕺🎤",
        "resposta": "Blinding Lights",
        "aliases": [],
        "dicas": [
            "É um sucesso dos anos 2020.",
            "Foi lançado por The Weeknd.",
            "O título fala de luzes fortes."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "👋👋🎤",
        "resposta": "Hello",
        "aliases": [],
        "dicas": [
            "É uma balada internacional.",
            "Foi lançada por Adele.",
            "O título é uma saudação."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🧨💔🎤",
        "resposta": "Wrecking Ball",
        "aliases": [],
        "dicas": [
            "É uma música pop intensa.",
            "Foi lançada por Miley Cyrus.",
            "O clipe ficou famoso por uma bola de demolição."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌹🎤🇧🇷",
        "resposta": "Evidências",
        "aliases": [],
        "dicas": [
            "É um clássico brasileiro.",
            "É muito cantada em karaokês.",
            "É um sucesso de Chitãozinho & Xororó."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌧️❤️🎤",
        "resposta": "Chuva de Prata",
        "aliases": [],
        "dicas": [
            "É uma música romântica brasileira.",
            "O título cita um fenômeno do céu.",
            "É conhecida na voz de Gal Costa e Roupa Nova."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "☄️💘🎤",
        "resposta": "Meteoro",
        "aliases": [],
        "dicas": [
            "É uma música sertaneja romântica.",
            "Foi um grande sucesso nos anos 2000.",
            "É de Luan Santana."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "👀💔🎤",
        "resposta": "Infiel",
        "aliases": [],
        "dicas": [
            "É uma música sertaneja.",
            "Fala sobre traição amorosa.",
            "É um sucesso de Marília Mendonça."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🧍‍♀️💃🎤",
        "resposta": "Envolver",
        "aliases": [],
        "dicas": [
            "É uma música brasileira com alcance internacional.",
            "Tem uma dança muito conhecida.",
            "É de Anitta."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌌💜🎤",
        "resposta": "Meu Abrigo",
        "aliases": [],
        "dicas": [
            "É uma música brasileira romântica.",
            "Foi lançada pelo grupo Melim.",
            "O título fala de proteção."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🧠💭🎤",
        "resposta": "Idiota",
        "aliases": [],
        "dicas": [
            "É uma música pop brasileira.",
            "Foi lançada por Jão.",
            "O título descreve alguém que age sem pensar."
        ]
    },
    {
        "categoria": "Músicas",
        "emoji": "🌙🎤💔",
        "resposta": "A Lua Me Traiu",
        "aliases": [],
        "dicas": [
            "É uma música brasileira dançante.",
            "Ficou famosa na voz de uma banda de forró.",
            "O título fala da lua."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🍄👨🏻⭐🏁",
        "resposta": "Super Mario",
        "aliases": [
            "Mario Bros"
        ],
        "dicas": [
            "É uma franquia de videogame.",
            "O protagonista é um encanador.",
            "Ele costuma salvar a princesa Peach."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🟩⛏️💎🏠",
        "resposta": "Minecraft",
        "aliases": [],
        "dicas": [
            "É um jogo de construção e sobrevivência.",
            "O mundo é formado por blocos.",
            "O jogador pode minerar e construir."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🦔💨💍",
        "resposta": "Sonic",
        "aliases": [
            "Sonic the Hedgehog"
        ],
        "dicas": [
            "É um personagem de videogame.",
            "Ele é extremamente veloz.",
            "É um ouriço azul."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "⚡🐭🎮",
        "resposta": "Pokémon",
        "aliases": [],
        "dicas": [
            "É uma franquia de jogos e animações.",
            "Criaturas são capturadas e treinadas.",
            "Pikachu é um dos personagens mais famosos."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🏎️🍌🐢",
        "resposta": "Mario Kart",
        "aliases": [],
        "dicas": [
            "É um jogo de corrida.",
            "Personagens da Nintendo competem.",
            "Casca de banana pode atrapalhar os adversários."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🧱👨‍🚀🔫",
        "resposta": "Fortnite",
        "aliases": [],
        "dicas": [
            "É um jogo online muito popular.",
            "Os jogadores competem em uma ilha.",
            "Construções e skins são parte do jogo."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "👻🔦🏚️",
        "resposta": "Luigi's Mansion",
        "aliases": [],
        "dicas": [
            "É um jogo da Nintendo.",
            "O protagonista enfrenta fantasmas.",
            "Luigi usa um aspirador especial."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🧟‍♂️🔫🏚️",
        "resposta": "Resident Evil",
        "aliases": [],
        "dicas": [
            "É uma franquia de terror e sobrevivência.",
            "Há criaturas infectadas e experimentos.",
            "A Umbrella Corporation é central."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🗡️🛡️🐉",
        "resposta": "The Legend of Zelda",
        "aliases": [],
        "dicas": [
            "É uma franquia de aventura.",
            "O herói costuma explorar masmorras.",
            "Link é o protagonista."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🚗💥🏙️",
        "resposta": "Grand Theft Auto",
        "aliases": [
            "GTA"
        ],
        "dicas": [
            "É uma franquia de mundo aberto.",
            "O jogador explora cidades e realiza missões.",
            "É conhecida pela sigla GTA."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "⚽🎮🏆",
        "resposta": "EA Sports FC",
        "aliases": [
            "FIFA"
        ],
        "dicas": [
            "É uma franquia de futebol virtual.",
            "Permite montar times e disputar partidas.",
            "É a sucessora da série FIFA."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🥊👊🎮",
        "resposta": "Mortal Kombat",
        "aliases": [],
        "dicas": [
            "É uma franquia de luta.",
            "Os personagens têm golpes especiais.",
            "É famosa pelos Fatalities."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🧟‍♀️🌱🌻",
        "resposta": "Plants vs. Zombies",
        "aliases": [],
        "dicas": [
            "É um jogo de estratégia.",
            "O jogador protege uma casa.",
            "Plantas combatem zumbis."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🧑‍🚀🚀👾",
        "resposta": "Among Us",
        "aliases": [],
        "dicas": [
            "É um jogo multiplayer.",
            "Há tripulantes e impostores.",
            "Os jogadores tentam descobrir quem está sabotando."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🦍🍌🛢️",
        "resposta": "Donkey Kong",
        "aliases": [],
        "dicas": [
            "É uma franquia clássica da Nintendo.",
            "O protagonista é um gorila.",
            "Bananas aparecem com frequência."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🦔🦊🦔🎮",
        "resposta": "Crash Bandicoot",
        "aliases": [],
        "dicas": [
            "É uma franquia clássica de videogame.",
            "O protagonista é um marsupial laranja.",
            "Ele gira para derrotar inimigos."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🏹🦖🌴",
        "resposta": "Horizon Zero Dawn",
        "aliases": [],
        "dicas": [
            "É um jogo de aventura futurista.",
            "A protagonista é Aloy.",
            "Máquinas têm aparência de animais."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🧙‍♂️🐺⚔️",
        "resposta": "The Witcher",
        "aliases": [],
        "dicas": [
            "É uma franquia de fantasia.",
            "O protagonista caça monstros.",
            "Geralt de Rívia é o personagem principal."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🚀🌌👽",
        "resposta": "Mass Effect",
        "aliases": [],
        "dicas": [
            "É uma franquia de ficção científica.",
            "O jogador explora a galáxia.",
            "O comandante Shepard é protagonista."
        ]
    },
    {
        "categoria": "Videogames",
        "emoji": "🧱🦸‍♂️🎮",
        "resposta": "LEGO Batman",
        "aliases": [],
        "dicas": [
            "É um jogo de aventura e humor.",
            "Personagens são feitos de blocos.",
            "O herói é o Batman em versão LEGO."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "👧🔴🐺🌲",
        "resposta": "Chapeuzinho Vermelho",
        "aliases": [],
        "dicas": [
            "É um conto infantil.",
            "A personagem visita a avó.",
            "Ela encontra um lobo no caminho."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "👃🪵🧚",
        "resposta": "Pinóquio",
        "aliases": [],
        "dicas": [
            "É uma história clássica.",
            "O protagonista é feito de madeira.",
            "Seu nariz cresce quando ele mente."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧜‍♀️🌊🐟",
        "resposta": "Sereia",
        "aliases": [],
        "dicas": [
            "É uma criatura lendária.",
            "Vive ligada ao mar.",
            "Tem corpo metade humano e metade peixe."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧙‍♀️🍎💤",
        "resposta": "Branca de Neve",
        "aliases": [],
        "dicas": [
            "É um conto clássico.",
            "Uma rainha sente inveja da protagonista.",
            "Uma maçã envenenada é importante."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🫘🌱☁️🏰",
        "resposta": "João e o Pé de Feijão",
        "aliases": [],
        "dicas": [
            "É um conto infantil.",
            "O protagonista troca algo por feijões mágicos.",
            "Uma planta cresce até as nuvens."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🐺🐷🏠",
        "resposta": "Os Três Porquinhos",
        "aliases": [],
        "dicas": [
            "É um conto infantil.",
            "Três irmãos constroem casas.",
            "Um lobo tenta derrubar as casas."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "👧🍬🏠🌳",
        "resposta": "João e Maria",
        "aliases": [],
        "dicas": [
            "É um conto dos irmãos Grimm.",
            "Duas crianças se perdem na floresta.",
            "Encontram uma casa feita de doces."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧞‍♂️🪔✨",
        "resposta": "Aladim",
        "aliases": [],
        "dicas": [
            "É uma história das Mil e Uma Noites.",
            "Um jovem encontra um objeto mágico.",
            "Um gênio aparece quando a lâmpada é esfregada."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧚‍♀️✨🌸",
        "resposta": "Fada",
        "aliases": [],
        "dicas": [
            "É uma criatura de contos fantásticos.",
            "Costuma ter poderes mágicos.",
            "É frequentemente representada com asas."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🐉🏰⚔️",
        "resposta": "Dragão",
        "aliases": [],
        "dicas": [
            "É uma criatura lendária.",
            "Aparece em mitos e histórias fantásticas.",
            "Costuma ser representado soltando fogo."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧛‍♂️🦇🩸",
        "resposta": "Vampiro",
        "aliases": [],
        "dicas": [
            "É uma criatura do folclore.",
            "É associado à noite e aos morcegos.",
            "Segundo a lenda, alimenta-se de sangue."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🐺🌕🌲",
        "resposta": "Lobisomem",
        "aliases": [],
        "dicas": [
            "É uma criatura lendária.",
            "Está associado à lua cheia.",
            "É metade humano e metade lobo."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧜‍♂️🔱🌊",
        "resposta": "Netuno",
        "aliases": [],
        "dicas": [
            "É uma figura da mitologia romana.",
            "Tem relação com os mares.",
            "Seu símbolo é um tridente."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🦉⚡🏛️",
        "resposta": "Atena",
        "aliases": [],
        "dicas": [
            "É uma deusa da mitologia grega.",
            "Está ligada à sabedoria e estratégia.",
            "A coruja é seu símbolo."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "⚡☁️👑",
        "resposta": "Zeus",
        "aliases": [],
        "dicas": [
            "É uma figura da mitologia grega.",
            "É o rei dos deuses do Olimpo.",
            "Controla os raios."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🐍👩‍🦰🪨",
        "resposta": "Medusa",
        "aliases": [],
        "dicas": [
            "É uma figura da mitologia grega.",
            "Seu cabelo é formado por serpentes.",
            "Seu olhar transforma pessoas em pedra."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🦌🌲🏹",
        "resposta": "Curupira",
        "aliases": [],
        "dicas": [
            "É uma figura do folclore brasileiro.",
            "Protege as florestas.",
            "Tem os pés virados para trás."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🌊👩‍🦰🐟",
        "resposta": "Iara",
        "aliases": [],
        "dicas": [
            "É uma personagem do folclore brasileiro.",
            "Vive nos rios.",
            "É uma sereia que encanta pescadores."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🧢🔴🌳",
        "resposta": "Saci-Pererê",
        "aliases": [],
        "dicas": [
            "É uma figura do folclore brasileiro.",
            "Gosta de fazer travessuras.",
            "Usa um gorro vermelho e tem uma perna só."
        ]
    },
    {
        "categoria": "Contos e lendas",
        "emoji": "🔥🐂🌌",
        "resposta": "Boitatá",
        "aliases": [],
        "dicas": [
            "É uma lenda do folclore brasileiro.",
            "Protege os campos e florestas.",
            "É representado como uma cobra de fogo."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇦🇷🐐⚽",
        "resposta": "Messi",
        "aliases": [
            "Lionel Messi"
        ],
        "dicas": [
            "É um jogador argentino.",
            "Já ganhou a Copa do Mundo.",
            "É considerado um dos maiores jogadores da história."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇵🇹🐐⚽",
        "resposta": "Cristiano Ronaldo",
        "aliases": [
            "CR7"
        ],
        "dicas": [
            "É um jogador português.",
            "É famoso pelo número 7.",
            "Seu apelido é CR7."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇧🇷👑⚽",
        "resposta": "Pelé",
        "aliases": [],
        "dicas": [
            "É um ídolo brasileiro.",
            "Ganhou três Copas do Mundo.",
            "É conhecido como Rei do Futebol."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇧🇷💃⚽",
        "resposta": "Neymar",
        "aliases": [
            "Neymar Jr"
        ],
        "dicas": [
            "É um jogador brasileiro.",
            "Já atuou no Barcelona e no PSG.",
            "É conhecido por dribles e habilidade."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇫🇷⚡⚽",
        "resposta": "Mbappé",
        "aliases": [
            "Kylian Mbappé"
        ],
        "dicas": [
            "É um jogador francês.",
            "Foi campeão mundial muito jovem.",
            "É conhecido por sua velocidade."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇧🇷🧤⚽",
        "resposta": "Alisson",
        "aliases": [
            "Alisson Becker"
        ],
        "dicas": [
            "É um goleiro brasileiro.",
            "Já jogou no Liverpool.",
            "É conhecido por suas defesas."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇧🇷🧱⚽",
        "resposta": "Vini Jr.",
        "aliases": [
            "Vinicius Junior"
        ],
        "dicas": [
            "É um jogador brasileiro.",
            "Atua no Real Madrid.",
            "É conhecido pela velocidade e dribles."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇦🇷🎩⚽",
        "resposta": "Maradona",
        "aliases": [
            "Diego Maradona"
        ],
        "dicas": [
            "Foi um jogador argentino.",
            "É um ídolo histórico do futebol.",
            "Fez o famoso gol da Mão de Deus."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇧🇷🦷⚽",
        "resposta": "Ronaldinho Gaúcho",
        "aliases": [
            "Ronaldinho"
        ],
        "dicas": [
            "É um ex-jogador brasileiro.",
            "Era conhecido pelo sorriso e habilidade.",
            "Ganhou a Bola de Ouro em 2005."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🇧🇷🧤🧱",
        "resposta": "Cássio",
        "aliases": [],
        "dicas": [
            "É um goleiro brasileiro.",
            "Ficou muito conhecido no Corinthians.",
            "Foi decisivo em conquistas importantes."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "⚫⚪🇧🇷",
        "resposta": "Corinthians",
        "aliases": [
            "Timão"
        ],
        "dicas": [
            "É um clube brasileiro.",
            "Sua torcida é conhecida como Fiel.",
            "Seu mascote é o Mosqueteiro."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔴⚫🇧🇷",
        "resposta": "Flamengo",
        "aliases": [
            "Mengão"
        ],
        "dicas": [
            "É um clube brasileiro.",
            "Sua torcida é conhecida como Nação.",
            "Seu mascote é o Urubu."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔵⚪🇧🇷",
        "resposta": "Grêmio",
        "aliases": [],
        "dicas": [
            "É um clube do Rio Grande do Sul.",
            "Seu estádio é a Arena do Grêmio.",
            "Seu mascote é o Mosqueteiro."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔴⚪⚽",
        "resposta": "Internacional",
        "aliases": [
            "Inter"
        ],
        "dicas": [
            "É um clube do Rio Grande do Sul.",
            "Sua torcida é conhecida como Colorada.",
            "Seu apelido é Inter."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🟢⚪🇧🇷",
        "resposta": "Palmeiras",
        "aliases": [
            "Verdão"
        ],
        "dicas": [
            "É um clube paulista.",
            "Sua torcida é conhecida como Mancha Verde.",
            "Seu mascote é o Porco."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🟡🟢🏆",
        "resposta": "Seleção Brasileira",
        "aliases": [
            "Brasil"
        ],
        "dicas": [
            "Representa o Brasil no futebol.",
            "É pentacampeã mundial.",
            "Seu uniforme tradicional é amarelo."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔵⚪🇦🇷",
        "resposta": "Argentina",
        "aliases": [
            "Seleção Argentina"
        ],
        "dicas": [
            "É uma seleção sul-americana.",
            "Tem Messi como um de seus maiores ídolos.",
            "Sua camisa tradicional é azul e branca."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔴⚪🇪🇸",
        "resposta": "Real Madrid",
        "aliases": [],
        "dicas": [
            "É um clube espanhol.",
            "É conhecido por muitos títulos europeus.",
            "Seu uniforme tradicional é branco."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔵🔴🇪🇸",
        "resposta": "Barcelona",
        "aliases": [
            "Barça"
        ],
        "dicas": [
            "É um clube espanhol.",
            "Seu estádio é o Camp Nou.",
            "Lionel Messi marcou época no clube."
        ]
    },
    {
        "categoria": "Futebol",
        "emoji": "🔴⚫🇮🇹",
        "resposta": "Milan",
        "aliases": [
            "AC Milan"
        ],
        "dicas": [
            "É um clube italiano.",
            "Tem tradição na Liga dos Campeões.",
            "Seu uniforme tradicional é vermelho e preto."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "✔️👟🏃",
        "resposta": "Nike",
        "aliases": [],
        "dicas": [
            "É uma marca esportiva.",
            "Fabrica roupas e calçados.",
            "Seu símbolo é conhecido como Swoosh."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🍎📱💻",
        "resposta": "Apple",
        "aliases": [],
        "dicas": [
            "É uma empresa de tecnologia.",
            "Produz celulares e computadores.",
            "Seu símbolo é uma maçã."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🍔🍟🥤",
        "resposta": "McDonald's",
        "aliases": [
            "McDonalds"
        ],
        "dicas": [
            "É uma rede de fast-food.",
            "É famosa por hambúrgueres e batatas fritas.",
            "Seu símbolo são os arcos dourados."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "Ⓜ️🍫🥜",
        "resposta": "M&M's",
        "aliases": [],
        "dicas": [
            "É uma marca de doces.",
            "Seus produtos são pequenos confeitos.",
            "São chocolates coloridos."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "👟🐆",
        "resposta": "Puma",
        "aliases": [],
        "dicas": [
            "É uma marca esportiva.",
            "Fabrica roupas e calçados.",
            "Seu logotipo é um felino saltando."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "📱🔵",
        "resposta": "Samsung",
        "aliases": [],
        "dicas": [
            "É uma empresa de tecnologia.",
            "Produz celulares e televisores.",
            "Sua linha de smartphones inclui Galaxy."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🧴🧼🌸",
        "resposta": "Natura",
        "aliases": [],
        "dicas": [
            "É uma marca brasileira.",
            "Trabalha com cosméticos e cuidados pessoais.",
            "É conhecida por perfumes e produtos de beleza."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🧴💄💋",
        "resposta": "O Boticário",
        "aliases": [
            "Boticário"
        ],
        "dicas": [
            "É uma marca brasileira.",
            "Vende perfumes e cosméticos.",
            "Tem lojas em todo o Brasil."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🥤🔴⚪",
        "resposta": "Coca-Cola",
        "aliases": [],
        "dicas": [
            "É uma marca de bebidas.",
            "É conhecida mundialmente.",
            "Seu refrigerante mais famoso é vendido em garrafas vermelhas."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🥤🔵",
        "resposta": "Pepsi",
        "aliases": [],
        "dicas": [
            "É uma marca de bebidas.",
            "É concorrente da Coca-Cola.",
            "Seu logotipo usa azul, vermelho e branco."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "📦🛒🚚",
        "resposta": "Amazon",
        "aliases": [],
        "dicas": [
            "É uma empresa de comércio eletrônico.",
            "Entrega produtos de várias categorias.",
            "Seu logotipo tem uma seta sorridente."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "📺🎬🍿",
        "resposta": "Netflix",
        "aliases": [],
        "dicas": [
            "É uma plataforma de streaming.",
            "Oferece filmes e séries.",
            "Seu símbolo é um N vermelho."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "▶️📺🔴",
        "resposta": "YouTube",
        "aliases": [],
        "dicas": [
            "É uma plataforma de vídeos.",
            "Criadores publicam conteúdo nela.",
            "Seu símbolo lembra um botão de reprodução."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "📸🟣📱",
        "resposta": "Instagram",
        "aliases": [],
        "dicas": [
            "É uma rede social.",
            "É muito usada para fotos e vídeos curtos.",
            "Seu ícone lembra uma câmera."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "💬🟢📱",
        "resposta": "WhatsApp",
        "aliases": [],
        "dicas": [
            "É um aplicativo de mensagens.",
            "Permite chamadas e envio de fotos.",
            "Seu símbolo é um balão verde."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🧸🧱🎨",
        "resposta": "LEGO",
        "aliases": [],
        "dicas": [
            "É uma marca de brinquedos.",
            "Seus produtos permitem montar construções.",
            "É famosa por blocos de encaixe."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🚗⚡🔋",
        "resposta": "Tesla",
        "aliases": [],
        "dicas": [
            "É uma empresa automotiva.",
            "É conhecida por veículos elétricos.",
            "Seu nome homenageia Nikola Tesla."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🍦🍫🥛",
        "resposta": "Nestlé",
        "aliases": [],
        "dicas": [
            "É uma empresa de alimentos.",
            "Produz chocolates, cafés e laticínios.",
            "Seu logotipo tem um ninho com pássaros."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🧼🧺👕",
        "resposta": "OMO",
        "aliases": [],
        "dicas": [
            "É uma marca de produtos de limpeza.",
            "É conhecida por detergente para roupas.",
            "Seu produto mais famoso é sabão em pó."
        ]
    },
    {
        "categoria": "Marcas",
        "emoji": "🧃🍊🥤",
        "resposta": "Tang",
        "aliases": [],
        "dicas": [
            "É uma marca de bebidas em pó.",
            "É misturada com água.",
            "Tem vários sabores de frutas."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍚🫘🥩🇧🇷",
        "resposta": "Feijoada",
        "aliases": [],
        "dicas": [
            "É um prato muito tradicional no Brasil.",
            "Costuma ser servido com acompanhamentos.",
            "Seu ingrediente principal é feijão preto."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍣🐟🍚",
        "resposta": "Sushi",
        "aliases": [],
        "dicas": [
            "É um prato de origem japonesa.",
            "Pode levar peixe cru.",
            "É feito geralmente com arroz temperado."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍫🥛🎂",
        "resposta": "Brigadeiro",
        "aliases": [],
        "dicas": [
            "É um doce muito popular no Brasil.",
            "É presença comum em festas.",
            "Leva chocolate e leite condensado."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍕🧀🍅",
        "resposta": "Pizza",
        "aliases": [],
        "dicas": [
            "É um prato muito popular.",
            "Pode ter vários recheios.",
            "Tem massa, molho e queijo."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥟🥩🧅",
        "resposta": "Pastel",
        "aliases": [],
        "dicas": [
            "É um salgado muito popular no Brasil.",
            "Pode ter recheios doces ou salgados.",
            "É frito e costuma ser vendido em feiras."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥖🧀🥩",
        "resposta": "Pão de queijo",
        "aliases": [],
        "dicas": [
            "É típico de Minas Gerais.",
            "É feito com polvilho e queijo.",
            "É um pãozinho redondo."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍮🥛🍯",
        "resposta": "Pudim",
        "aliases": [],
        "dicas": [
            "É uma sobremesa muito popular.",
            "Tem textura cremosa.",
            "Costuma levar calda de caramelo."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍿🎬🧂",
        "resposta": "Pipoca",
        "aliases": [],
        "dicas": [
            "É muito consumida em cinemas.",
            "Pode ser doce ou salgada.",
            "É feita com milho que estoura."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥥🍬🇧🇷",
        "resposta": "Cocada",
        "aliases": [],
        "dicas": [
            "É um doce tradicional brasileiro.",
            "Pode ser branca ou queimada.",
            "Seu ingrediente principal é coco."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥩🔥🍢",
        "resposta": "Churrasco",
        "aliases": [],
        "dicas": [
            "É comum em reuniões e comemorações.",
            "Pode ter diferentes tipos de carne.",
            "É preparado na brasa."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍝🍅🧀",
        "resposta": "Macarronada",
        "aliases": [],
        "dicas": [
            "É um prato de origem italiana.",
            "Pode levar molho vermelho ou branco.",
            "Seu ingrediente principal é massa."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥞🍯🍓",
        "resposta": "Panqueca",
        "aliases": [],
        "dicas": [
            "Pode ser doce ou salgada.",
            "É preparada em uma frigideira.",
            "Pode receber mel, frutas ou recheios."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍔🥬🧀",
        "resposta": "Hambúrguer",
        "aliases": [],
        "dicas": [
            "É muito popular em lanchonetes.",
            "Pode levar queijo, salada e molhos.",
            "É servido entre duas partes de pão."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🌭🥖🌭",
        "resposta": "Cachorro-quente",
        "aliases": [],
        "dicas": [
            "É um lanche muito popular.",
            "Pode levar purê, milho e batata palha.",
            "O ingrediente principal é salsicha."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍨🍦🍫",
        "resposta": "Sorvete",
        "aliases": [],
        "dicas": [
            "É uma sobremesa gelada.",
            "Pode ter vários sabores.",
            "É feito para ser consumido bem frio."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥑🍋🧂",
        "resposta": "Guacamole",
        "aliases": [],
        "dicas": [
            "É um prato de origem mexicana.",
            "É servido como acompanhamento ou molho.",
            "Seu ingrediente principal é abacate."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🥣🍌🥛",
        "resposta": "Açaí",
        "aliases": [],
        "dicas": [
            "É muito consumido no Brasil.",
            "Pode ser servido com frutas e granola.",
            "É feito de uma fruta roxa amazônica."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍵🧉🌿",
        "resposta": "Chimarrão",
        "aliases": [],
        "dicas": [
            "É uma bebida tradicional do Sul.",
            "É compartilhada em uma cuia.",
            "É feita com erva-mate."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "☕🥛🍫",
        "resposta": "Cappuccino",
        "aliases": [],
        "dicas": [
            "É uma bebida à base de café.",
            "Costuma levar leite vaporizado.",
            "Pode ter espuma e chocolate em pó."
        ]
    },
    {
        "categoria": "Comidas e bebidas",
        "emoji": "🍋🧊🥤",
        "resposta": "Limonada",
        "aliases": [],
        "dicas": [
            "É uma bebida refrescante.",
            "Pode ser adoçada.",
            "É preparada com limão e água."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦒🌳🟡",
        "resposta": "Girafa",
        "aliases": [],
        "dicas": [
            "É um animal africano.",
            "Consegue alcançar folhas muito altas.",
            "Tem o pescoço muito comprido."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🐼🎋🇨🇳",
        "resposta": "Panda",
        "aliases": [
            "Urso panda"
        ],
        "dicas": [
            "É um mamífero associado à China.",
            "É conhecido por sua pelagem preta e branca.",
            "Adora comer bambu."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🐙🌊🦑",
        "resposta": "Polvo",
        "aliases": [],
        "dicas": [
            "É um animal marinho.",
            "Consegue mudar de cor e se camuflar.",
            "Tem oito braços."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦘🇦🇺🌿",
        "resposta": "Canguru",
        "aliases": [],
        "dicas": [
            "É muito associado à Austrália.",
            "A fêmea tem uma bolsa na barriga.",
            "Se locomove dando grandes saltos."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦩🌸💧",
        "resposta": "Flamingo",
        "aliases": [],
        "dicas": [
            "É uma ave de pernas longas.",
            "Costuma viver em áreas alagadas.",
            "Sua plumagem é rosada."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦥🌳🍃",
        "resposta": "Bicho-preguiça",
        "aliases": [
            "Preguiça"
        ],
        "dicas": [
            "Vive principalmente nas árvores.",
            "Move-se lentamente.",
            "Seu nome já indica seu ritmo."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦔🍂🌰",
        "resposta": "Ouriço",
        "aliases": [
            "Ouriço-cacheiro"
        ],
        "dicas": [
            "É um pequeno mamífero.",
            "Tem espinhos pelo corpo.",
            "Quando ameaçado, pode se enrolar."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🐬🌊💦",
        "resposta": "Golfinho",
        "aliases": [],
        "dicas": [
            "É um mamífero marinho.",
            "É conhecido por sua inteligência.",
            "Costuma saltar sobre a água."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🐋🌊💦",
        "resposta": "Baleia",
        "aliases": [],
        "dicas": [
            "É um mamífero marinho.",
            "Pode atingir tamanhos enormes.",
            "Respira ar pela superfície da água."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦓🌿⚫",
        "resposta": "Zebra",
        "aliases": [],
        "dicas": [
            "É um animal africano.",
            "Parece um cavalo.",
            "Seu corpo tem listras pretas e brancas."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦚🌈🪶",
        "resposta": "Pavão",
        "aliases": [],
        "dicas": [
            "É uma ave conhecida por sua beleza.",
            "O macho exibe penas coloridas.",
            "Sua cauda forma um grande leque."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🐪🏜️🌞",
        "resposta": "Camelo",
        "aliases": [],
        "dicas": [
            "É adaptado a regiões desérticas.",
            "Pode passar longos períodos sem água.",
            "Tem corcovas nas costas."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦦🌊🐚",
        "resposta": "Lontra",
        "aliases": [],
        "dicas": [
            "É um mamífero semiaquático.",
            "É conhecida por brincar na água.",
            "Pode usar pedras para abrir conchas."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦏🌿🦴",
        "resposta": "Rinoceronte",
        "aliases": [],
        "dicas": [
            "É um mamífero de grande porte.",
            "Tem pele espessa.",
            "Possui um ou dois chifres no focinho."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦛💧🌿",
        "resposta": "Hipopótamo",
        "aliases": [],
        "dicas": [
            "Passa bastante tempo na água.",
            "É um animal muito pesado.",
            "Tem uma boca enorme."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦜🌴🗣️",
        "resposta": "Papagaio",
        "aliases": [],
        "dicas": [
            "É uma ave tropical.",
            "Pode imitar sons e palavras.",
            "Tem bico curvo e penas coloridas."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦢💧🤍",
        "resposta": "Cisne",
        "aliases": [],
        "dicas": [
            "É uma ave aquática.",
            "É conhecido por sua elegância.",
            "Costuma ter pescoço longo e plumagem branca."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦡🌳🌙",
        "resposta": "Texugo",
        "aliases": [],
        "dicas": [
            "É um mamífero que vive em tocas.",
            "Tem corpo robusto e patas fortes.",
            "É conhecido por cavar o solo."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦌🌲🍃",
        "resposta": "Veado",
        "aliases": [],
        "dicas": [
            "É um mamífero herbívoro.",
            "Vive em florestas e campos.",
            "O macho de várias espécies tem galhadas."
        ]
    },
    {
        "categoria": "Animais",
        "emoji": "🦎☀️🪨",
        "resposta": "Lagartixa",
        "aliases": [],
        "dicas": [
            "É um pequeno réptil.",
            "Pode subir paredes e tetos.",
            "Tem dedos adaptados para aderir às superfícies."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🗼🥐🇫🇷",
        "resposta": "França",
        "aliases": [
            "Paris"
        ],
        "dicas": [
            "É um destino turístico famoso.",
            "É conhecida por gastronomia e arte.",
            "Sua capital é Paris."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🗾🍣🗻🇯🇵",
        "resposta": "Japão",
        "aliases": [],
        "dicas": [
            "É um país asiático.",
            "É conhecido pela tecnologia e cultura tradicional.",
            "Sua bandeira tem um círculo vermelho."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏖️🗿⚽🇧🇷",
        "resposta": "Rio de Janeiro",
        "aliases": [
            "Rio"
        ],
        "dicas": [
            "É uma cidade brasileira.",
            "Tem praias muito famosas.",
            "O Cristo Redentor fica lá."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🗽🍎🚕🇺🇸",
        "resposta": "Nova York",
        "aliases": [
            "New York"
        ],
        "dicas": [
            "É uma cidade dos Estados Unidos.",
            "Tem a Estátua da Liberdade.",
            "É conhecida como a cidade que nunca dorme."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏛️🍝🛵🇮🇹",
        "resposta": "Itália",
        "aliases": [
            "Roma"
        ],
        "dicas": [
            "É um país europeu.",
            "É conhecido por massas e história antiga.",
            "Sua capital é Roma."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏰🍺🥨🇩🇪",
        "resposta": "Alemanha",
        "aliases": [
            "Berlim"
        ],
        "dicas": [
            "É um país europeu.",
            "É conhecido por castelos e cerveja.",
            "Sua capital é Berlim."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🌷🚲🧀🇳🇱",
        "resposta": "Países Baixos",
        "aliases": [
            "Holanda",
            "Amsterdã"
        ],
        "dicas": [
            "É um país europeu.",
            "É conhecido por bicicletas e tulipas.",
            "Amsterdã é sua capital."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🐨🦘🏄🇦🇺",
        "resposta": "Austrália",
        "aliases": [],
        "dicas": [
            "É um país e continente.",
            "Tem animais muito característicos.",
            "Cangurus e coalas são símbolos conhecidos."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏜️🐪🕌🇪🇬",
        "resposta": "Egito",
        "aliases": [],
        "dicas": [
            "É um país do norte da África.",
            "Tem uma civilização antiga famosa.",
            "As pirâmides de Gizé ficam lá."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🕌🌙🐫🇹🇷",
        "resposta": "Turquia",
        "aliases": [
            "Türkiye"
        ],
        "dicas": [
            "É um país entre Europa e Ásia.",
            "Istambul é uma cidade muito conhecida.",
            "É famosa por seus bazares e mesquitas."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🌉🚋🌁🇺🇸",
        "resposta": "São Francisco",
        "aliases": [
            "San Francisco"
        ],
        "dicas": [
            "É uma cidade da Califórnia.",
            "É conhecida por uma famosa ponte vermelha.",
            "A ponte se chama Golden Gate."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🎡🌫️🇬🇧",
        "resposta": "Londres",
        "aliases": [],
        "dicas": [
            "É uma capital europeia.",
            "Tem o Big Ben e o Palácio de Buckingham.",
            "É a capital do Reino Unido."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏔️🧀⌚🇨🇭",
        "resposta": "Suíça",
        "aliases": [],
        "dicas": [
            "É um país europeu.",
            "É conhecido por relógios e chocolate.",
            "Tem os Alpes em seu território."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🕌🛕🐘🇮🇳",
        "resposta": "Índia",
        "aliases": [],
        "dicas": [
            "É um país do sul da Ásia.",
            "É conhecido por sua diversidade cultural.",
            "O Taj Mahal fica lá."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🌮🌵🎺🇲🇽",
        "resposta": "México",
        "aliases": [
            "Cidade do México"
        ],
        "dicas": [
            "É um país da América do Norte.",
            "É conhecido por tacos e festas tradicionais.",
            "Sua capital tem o mesmo nome do país."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏝️🥥🌊🇹🇭",
        "resposta": "Tailândia",
        "aliases": [],
        "dicas": [
            "É um país do Sudeste Asiático.",
            "Tem praias tropicais e templos.",
            "Bangkok é sua capital."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏙️🎰🌵🇺🇸",
        "resposta": "Las Vegas",
        "aliases": [],
        "dicas": [
            "É uma cidade dos Estados Unidos.",
            "É famosa por entretenimento e cassinos.",
            "Fica no estado de Nevada."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🗿🌋🏝️🇨🇱",
        "resposta": "Chile",
        "aliases": [],
        "dicas": [
            "É um país comprido na América do Sul.",
            "Tem o deserto do Atacama.",
            "Santiago é sua capital."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🏙️🎭🌳🇧🇷",
        "resposta": "São Paulo",
        "aliases": [],
        "dicas": [
            "É uma cidade brasileira muito populosa.",
            "É um grande centro econômico e cultural.",
            "Sua sigla é SP."
        ]
    },
    {
        "categoria": "Países e cidades",
        "emoji": "🌊🏖️🎉🇧🇷",
        "resposta": "Salvador",
        "aliases": [],
        "dicas": [
            "É uma capital do Nordeste brasileiro.",
            "É famosa pelo carnaval e pela cultura afro-brasileira.",
            "É a capital da Bahia."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🚒🔥🧯👨‍🚒",
        "resposta": "Bombeiro",
        "aliases": [
            "Bombeira"
        ],
        "dicas": [
            "É uma profissão que ajuda em emergências.",
            "Trabalha em situações de incêndio.",
            "Utiliza caminhão e mangueiras."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "👩‍⚕️🏥💉",
        "resposta": "Médico",
        "aliases": [
            "Médica",
            "Doutor",
            "Doutora"
        ],
        "dicas": [
            "É uma profissão da área da saúde.",
            "Atende pessoas doentes.",
            "Pode trabalhar em hospitais e consultórios."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "👩‍🏫📚🏫",
        "resposta": "Professor",
        "aliases": [
            "Professora"
        ],
        "dicas": [
            "Trabalha com educação.",
            "Ensina alunos em escolas ou cursos.",
            "Pode dar aulas de várias matérias."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "👨‍🍳🍳🔪",
        "resposta": "Cozinheiro",
        "aliases": [
            "Cozinheira",
            "Chef"
        ],
        "dicas": [
            "Trabalha preparando alimentos.",
            "Pode atuar em restaurantes.",
            "Usa panelas, facas e fogão."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "👮‍♀️🚓🚨",
        "resposta": "Policial",
        "aliases": [
            "Policial militar"
        ],
        "dicas": [
            "Trabalha com segurança pública.",
            "Pode patrulhar ruas e investigar crimes.",
            "Usa uniforme e distintivo."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "✂️💇‍♀️💈",
        "resposta": "Cabeleireiro",
        "aliases": [
            "Cabeleireira"
        ],
        "dicas": [
            "Trabalha com beleza.",
            "Cuida dos cabelos.",
            "Usa tesoura, escova e secador."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🦷🪥😁",
        "resposta": "Dentista",
        "aliases": [
            "Odontologista"
        ],
        "dicas": [
            "É uma profissão da área da saúde.",
            "Cuida da boca e dos dentes.",
            "Usa instrumentos odontológicos."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "⚖️👩‍⚖️📚",
        "resposta": "Advogado",
        "aliases": [
            "Advogada"
        ],
        "dicas": [
            "Trabalha com leis.",
            "Pode representar clientes em processos.",
            "Atua na área jurídica."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🔧🚗🛠️",
        "resposta": "Mecânico",
        "aliases": [
            "Mecânica"
        ],
        "dicas": [
            "Trabalha com veículos e máquinas.",
            "Faz manutenção e reparos.",
            "Usa ferramentas para consertar motores."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "📸🎞️🧑‍🎨",
        "resposta": "Fotógrafo",
        "aliases": [
            "Fotógrafa"
        ],
        "dicas": [
            "Trabalha com imagens.",
            "Registra pessoas, lugares e eventos.",
            "Usa uma câmera."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "⏰💤🛏️",
        "resposta": "Despertador",
        "aliases": [
            "Relógio despertador",
            "Alarme"
        ],
        "dicas": [
            "É um objeto usado no dia a dia.",
            "Ajuda a organizar horários.",
            "Serve para acordar as pessoas."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "☂️🌧️🚶",
        "resposta": "Guarda-chuva",
        "aliases": [
            "Sombrinha"
        ],
        "dicas": [
            "É útil em dias chuvosos.",
            "Pode ser carregado na bolsa.",
            "Protege da chuva."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🔑🚪🏠",
        "resposta": "Chave",
        "aliases": [],
        "dicas": [
            "É um objeto pequeno.",
            "É usada para abrir ou fechar algo.",
            "Costuma abrir fechaduras."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🪞💄👀",
        "resposta": "Espelho",
        "aliases": [],
        "dicas": [
            "É comum em casas e banheiros.",
            "Ajuda na hora de se arrumar.",
            "Reflete a imagem de quem olha."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🧹🧼🏠",
        "resposta": "Vassoura",
        "aliases": [],
        "dicas": [
            "É um objeto de limpeza.",
            "É usada dentro e fora de casa.",
            "Serve para varrer o chão."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "📱🔋💬",
        "resposta": "Celular",
        "aliases": [
            "Telefone"
        ],
        "dicas": [
            "É um aparelho eletrônico.",
            "Permite comunicação e acesso à internet.",
            "É um telefone portátil."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🎧🎵🔊",
        "resposta": "Fone de ouvido",
        "aliases": [
            "Headphone"
        ],
        "dicas": [
            "É um acessório eletrônico.",
            "Permite ouvir áudio individualmente.",
            "É colocado nas orelhas."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🧊🥤❄️",
        "resposta": "Geladeira",
        "aliases": [
            "Refrigerador"
        ],
        "dicas": [
            "É um eletrodoméstico.",
            "Ajuda a conservar alimentos.",
            "Mantém comida e bebida geladas."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🧺👕🫧",
        "resposta": "Máquina de lavar",
        "aliases": [
            "Lavadora"
        ],
        "dicas": [
            "É um eletrodoméstico.",
            "É usada em tarefas domésticas.",
            "Lava roupas automaticamente."
        ]
    },
    {
        "categoria": "Profissões e objetos",
        "emoji": "🛏️🧸🌙",
        "resposta": "Travesseiro",
        "aliases": [],
        "dicas": [
            "É usado na hora de dormir.",
            "Fica sobre a cama.",
            "Apoia a cabeça."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚗🛣️⛽",
        "resposta": "Carro",
        "aliases": [
            "Automóvel"
        ],
        "dicas": [
            "É um meio de transporte terrestre.",
            "Pode ter duas ou quatro portas.",
            "É muito usado para viagens e deslocamentos."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🏍️🪖🛣️",
        "resposta": "Motocicleta",
        "aliases": [
            "Moto"
        ],
        "dicas": [
            "É um veículo de duas rodas.",
            "Exige capacete para pilotar.",
            "Também é chamada de moto."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚲🚴‍♀️🌳",
        "resposta": "Bicicleta",
        "aliases": [
            "Bike"
        ],
        "dicas": [
            "É um meio de transporte sem motor.",
            "Tem duas rodas e pedais.",
            "A pessoa precisa pedalar."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚆🛤️🚉",
        "resposta": "Trem",
        "aliases": [
            "Comboio"
        ],
        "dicas": [
            "É um transporte coletivo.",
            "Circula sobre trilhos.",
            "Pode transportar passageiros e cargas."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "✈️☁️🧳",
        "resposta": "Avião",
        "aliases": [],
        "dicas": [
            "É usado em viagens longas.",
            "Transporta passageiros pelo céu.",
            "Tem asas e turbinas."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚢🌊⚓",
        "resposta": "Navio",
        "aliases": [],
        "dicas": [
            "É um transporte aquático de grande porte.",
            "Pode levar pessoas ou mercadorias.",
            "Navega pelos oceanos."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚁🚑🌤️",
        "resposta": "Helicóptero",
        "aliases": [],
        "dicas": [
            "É uma aeronave.",
            "Consegue pousar em espaços menores que um avião.",
            "Tem hélices no topo."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚌🚏👨‍👩‍👧‍👦",
        "resposta": "Ônibus",
        "aliases": [
            "Onibus"
        ],
        "dicas": [
            "É um transporte coletivo terrestre.",
            "Para em pontos específicos.",
            "Leva muitos passageiros."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚕💛🏙️",
        "resposta": "Táxi",
        "aliases": [
            "Taxi"
        ],
        "dicas": [
            "É um transporte individual pago.",
            "Pode ser chamado na rua ou por aplicativo.",
            "Seu motorista leva passageiros ao destino."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚜🌾🚜",
        "resposta": "Trator",
        "aliases": [],
        "dicas": [
            "É um veículo usado no campo.",
            "Ajuda em trabalhos agrícolas.",
            "Tem rodas grandes e muita força."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚑🏥🚨",
        "resposta": "Ambulância",
        "aliases": [],
        "dicas": [
            "É um veículo de emergência.",
            "Transporta pacientes.",
            "Tem sirene e costuma ser branca."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚒🔥🧑‍🚒",
        "resposta": "Caminhão de bombeiros",
        "aliases": [
            "Caminhao de bombeiros"
        ],
        "dicas": [
            "É um veículo de emergência.",
            "Ajuda a combater incêndios.",
            "Costuma ser vermelho e levar mangueiras."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚓👮‍♂️🚨",
        "resposta": "Viatura policial",
        "aliases": [
            "Carro de polícia"
        ],
        "dicas": [
            "É usada por agentes de segurança.",
            "Pode ter sirene e luzes especiais.",
            "É o veículo da polícia."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚐🧳🛣️",
        "resposta": "Van",
        "aliases": [],
        "dicas": [
            "É maior que um carro comum.",
            "Pode transportar grupos de pessoas.",
            "É muito usada em viagens e transporte escolar."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚢🛳️🍹",
        "resposta": "Navio de cruzeiro",
        "aliases": [
            "Cruzeiro"
        ],
        "dicas": [
            "É usado para viagens de lazer.",
            "Tem cabines, restaurantes e piscinas.",
            "É um grande navio turístico."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚠🏔️🎿",
        "resposta": "Teleférico",
        "aliases": [],
        "dicas": [
            "É um transporte suspenso por cabos.",
            "É comum em montanhas e pontos turísticos.",
            "Leva pessoas em cabines pelo ar."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🛴🪖🔋",
        "resposta": "Patinete elétrico",
        "aliases": [],
        "dicas": [
            "É um veículo individual.",
            "Tem uma plataforma para apoiar os pés.",
            "Pode ser movido por motor elétrico."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🚂💨🛤️",
        "resposta": "Locomotiva",
        "aliases": [],
        "dicas": [
            "É a parte que puxa um trem.",
            "Pode funcionar a vapor, diesel ou eletricidade.",
            "Fica na frente da composição ferroviária."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "🛶🌊🪵",
        "resposta": "Canoa",
        "aliases": [],
        "dicas": [
            "É uma embarcação pequena.",
            "Pode ser movida com remos.",
            "É usada em rios e lagos."
        ]
    },
    {
        "categoria": "Transportes",
        "emoji": "⛵🌬️🌊",
        "resposta": "Veleiro",
        "aliases": [],
        "dicas": [
            "É uma embarcação de lazer ou viagem.",
            "Usa o vento para se movimentar.",
            "Tem velas."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌈🌧️☀️",
        "resposta": "Arco-íris",
        "aliases": [],
        "dicas": [
            "É um fenômeno natural no céu.",
            "Costuma aparecer depois da chuva.",
            "Tem várias cores em forma de arco."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌪️🏠💨",
        "resposta": "Tornado",
        "aliases": [],
        "dicas": [
            "É um fenômeno atmosférico intenso.",
            "Pode causar grandes estragos.",
            "É uma coluna de ar giratória."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌋🔥🌫️",
        "resposta": "Vulcão",
        "aliases": [],
        "dicas": [
            "É uma formação geológica.",
            "Pode expelir lava e cinzas.",
            "Quando entra em erupção, libera material do interior da Terra."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌊🌕🏖️",
        "resposta": "Maré",
        "aliases": [],
        "dicas": [
            "Está relacionada ao movimento dos oceanos.",
            "Sobe e desce ao longo do dia.",
            "É influenciada principalmente pela Lua."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "❄️🌨️⛄",
        "resposta": "Neve",
        "aliases": [],
        "dicas": [
            "É uma forma de precipitação.",
            "Acontece em temperaturas baixas.",
            "É formada por cristais de gelo."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "⚡🌩️🌧️",
        "resposta": "Tempestade",
        "aliases": [],
        "dicas": [
            "É uma condição climática intensa.",
            "Pode trazer chuva forte e vento.",
            "Pode incluir raios e trovões."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌫️🌁🚗",
        "resposta": "Neblina",
        "aliases": [
            "Nevoeiro"
        ],
        "dicas": [
            "Reduz a visibilidade.",
            "É comum em manhãs frias.",
            "Parece uma nuvem próxima ao solo."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "☀️🏜️🥵",
        "resposta": "Onda de calor",
        "aliases": [],
        "dicas": [
            "É um período de temperaturas muito elevadas.",
            "Pode durar vários dias.",
            "Faz o clima ficar excepcionalmente quente."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌵🏜️🌞",
        "resposta": "Deserto",
        "aliases": [],
        "dicas": [
            "É um ambiente muito seco.",
            "Pode ter temperaturas extremas.",
            "Tem pouca chuva e vegetação escassa."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌳🌲🦜",
        "resposta": "Floresta",
        "aliases": [],
        "dicas": [
            "É um ambiente com muitas árvores.",
            "Abriga grande biodiversidade.",
            "Pode ser tropical, temperada ou boreal."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🏔️❄️🧗",
        "resposta": "Montanha",
        "aliases": [],
        "dicas": [
            "É uma grande elevação natural.",
            "Pode ter picos nevados.",
            "É procurada por alpinistas."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🏞️💧🪨",
        "resposta": "Cachoeira",
        "aliases": [
            "Queda d'água"
        ],
        "dicas": [
            "É uma atração natural.",
            "A água cai de uma altura.",
            "Pode formar piscinas naturais."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌊🏝️🐚",
        "resposta": "Praia",
        "aliases": [],
        "dicas": [
            "É um ambiente costeiro.",
            "É muito procurada para lazer.",
            "Tem faixa de areia junto ao mar."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌳🍂🍁",
        "resposta": "Outono",
        "aliases": [],
        "dicas": [
            "É uma estação do ano.",
            "Acontece entre o verão e o inverno.",
            "Em muitos lugares as folhas mudam de cor e caem."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌸🌼🐝",
        "resposta": "Primavera",
        "aliases": [],
        "dicas": [
            "É uma estação do ano.",
            "É associada ao florescimento.",
            "Vem depois do inverno."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "☀️🏖️🍉",
        "resposta": "Verão",
        "aliases": [],
        "dicas": [
            "É uma estação do ano.",
            "Costuma ter dias mais quentes.",
            "É associado a férias e praia."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🧊🧣☕",
        "resposta": "Inverno",
        "aliases": [],
        "dicas": [
            "É uma estação do ano.",
            "Costuma ter temperaturas mais baixas.",
            "É associado a frio e agasalhos."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌱🌾🌻",
        "resposta": "Plantação",
        "aliases": [
            "Lavoura"
        ],
        "dicas": [
            "É uma área cultivada.",
            "Pode produzir alimentos ou fibras.",
            "Envolve o cultivo de plantas."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌌⭐🌠",
        "resposta": "Via Láctea",
        "aliases": [],
        "dicas": [
            "É uma estrutura astronômica.",
            "Abriga o nosso Sistema Solar.",
            "É a galáxia onde está a Terra."
        ]
    },
    {
        "categoria": "Natureza e clima",
        "emoji": "🌕🌑🌓",
        "resposta": "Fases da Lua",
        "aliases": [],
        "dicas": [
            "Mudam a aparência do satélite natural.",
            "O ciclo se repete ao longo do mês.",
            "Incluem nova, cheia, crescente e minguante."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🪥🦷🫧",
        "resposta": "Escova de dentes",
        "aliases": [],
        "dicas": [
            "É usada na higiene pessoal.",
            "Costuma ser usada com creme dental.",
            "Ajuda a limpar os dentes."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧴🫧🚿",
        "resposta": "Shampoo",
        "aliases": [
            "Xampu"
        ],
        "dicas": [
            "É um produto de higiene.",
            "É usado durante o banho.",
            "Serve para lavar os cabelos."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧻🚽🧼",
        "resposta": "Papel higiênico",
        "aliases": [],
        "dicas": [
            "É um item comum no banheiro.",
            "É descartável.",
            "É usado na higiene após usar o vaso sanitário."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧊🥤🧃",
        "resposta": "Garrafa térmica",
        "aliases": [],
        "dicas": [
            "É um recipiente reutilizável.",
            "Ajuda a manter a temperatura de bebidas.",
            "Pode conservar líquidos quentes ou frios."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "👜💄🔑",
        "resposta": "Bolsa",
        "aliases": [],
        "dicas": [
            "É um acessório do dia a dia.",
            "Serve para carregar objetos pessoais.",
            "Pode ser usada no ombro ou na mão."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "👓👀📚",
        "resposta": "Óculos",
        "aliases": [],
        "dicas": [
            "É um acessório usado no rosto.",
            "Pode corrigir a visão ou proteger os olhos.",
            "Tem lentes e hastes."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧢☀️👒",
        "resposta": "Boné",
        "aliases": [],
        "dicas": [
            "É um acessório de vestuário.",
            "Ajuda a proteger do sol.",
            "Tem aba na parte da frente."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "👟🧦🏃",
        "resposta": "Tênis",
        "aliases": [],
        "dicas": [
            "É um tipo de calçado.",
            "É usado para caminhar e praticar esportes.",
            "Costuma ter sola flexível."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧤❄️👐",
        "resposta": "Luva",
        "aliases": [],
        "dicas": [
            "É um acessório de vestuário.",
            "Cobre as mãos e os dedos.",
            "Pode proteger do frio."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧣🧥❄️",
        "resposta": "Cachecol",
        "aliases": [],
        "dicas": [
            "É um acessório de inverno.",
            "É usado ao redor do pescoço.",
            "Ajuda a proteger do frio."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🕯️🔥🎂",
        "resposta": "Vela",
        "aliases": [],
        "dicas": [
            "Pode ser usada para iluminar ou decorar.",
            "Tem um pavio.",
            "É comum em aniversários."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "✂️📄🖇️",
        "resposta": "Tesoura",
        "aliases": [],
        "dicas": [
            "É um objeto de papelaria e uso doméstico.",
            "Tem duas lâminas.",
            "Serve para cortar papel e outros materiais."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "📚🖊️🎒",
        "resposta": "Caderno",
        "aliases": [],
        "dicas": [
            "É muito usado em escolas.",
            "Tem folhas para escrever.",
            "Pode ser pautado ou sem pauta."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🖨️📄💻",
        "resposta": "Impressora",
        "aliases": [],
        "dicas": [
            "É um equipamento eletrônico.",
            "Pode ser conectada a um computador.",
            "Produz cópias em papel."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🔦🔋🌑",
        "resposta": "Lanterna",
        "aliases": [],
        "dicas": [
            "É útil quando falta iluminação.",
            "Pode funcionar com pilhas ou bateria.",
            "Produz um feixe de luz."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧯🔥🚨",
        "resposta": "Extintor",
        "aliases": [],
        "dicas": [
            "É um equipamento de segurança.",
            "Fica em prédios e veículos.",
            "É usado para apagar princípios de incêndio."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧲📎🧰",
        "resposta": "Ímã",
        "aliases": [],
        "dicas": [
            "É um objeto com propriedade magnética.",
            "Pode atrair certos metais.",
            "É comum em geladeiras."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🪡🧵🧶",
        "resposta": "Agulha",
        "aliases": [],
        "dicas": [
            "É usada em costura.",
            "É fina e pontiaguda.",
            "Pode passar linha pelo tecido."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🪑🪵🏠",
        "resposta": "Cadeira",
        "aliases": [],
        "dicas": [
            "É um móvel comum.",
            "Tem assento e encosto.",
            "Serve para uma pessoa se sentar."
        ]
    },
    {
        "categoria": "Objetos e cotidiano",
        "emoji": "🧳✈️🏨",
        "resposta": "Mala",
        "aliases": [],
        "dicas": [
            "É usada em viagens.",
            "Serve para guardar roupas e objetos.",
            "Pode ter rodinhas."
        ]
    }
]

PARTIDAS = {}
# Cada grupo mantém seu próprio histórico de desafios já sorteados.
DESAFIOS_USADOS = {}


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower().strip())
    texto = "".join(
        letra for letra in texto
        if unicodedata.category(letra) != "Mn"
    )
    texto = re.sub(r"[^a-z0-9 ]", " ", texto)
    return " ".join(texto.split())


def resposta_correta(texto: str, desafio: dict) -> bool:
    tentativa = normalizar(texto)
    respostas = [desafio["resposta"], *desafio.get("aliases", [])]

    for resposta in respostas:
        correta = normalizar(resposta)
        if tentativa == correta:
            return True

        if len(correta) >= 6 and abs(len(tentativa) - len(correta)) <= 1:
            if SequenceMatcher(None, tentativa, correta).ratio() >= 0.91:
                return True

    return False


def sortear_desafio(chat_id: int):
    usados = DESAFIOS_USADOS.setdefault(chat_id, set())
    disponiveis = [
        i for i in range(len(DESAFIOS))
        if i not in usados
    ]
    if not disponiveis:
        return None

    indice = random.choice(disponiveis)
    usados.add(indice)
    return DESAFIOS[indice]


def formatar_desafio(desafio: dict) -> str:
    return (
        "🎭 DESAFIO EMOJI!\n\n"
        f"{desafio['emoji']}\n\n"
        "O que esses emojis representam?\n\n"
        "💡 Digite /dica se precisar de ajuda."
    )


async def iniciar_rodada(chat_id: int, context: ContextTypes.DEFAULT_TYPE):
    desafio = sortear_desafio(chat_id)

    if desafio is None:
        PARTIDAS.pop(chat_id, None)
        await context.bot.send_message(
            chat_id,
            "🏁 Acabaram os 400 desafios inéditos!\n"
            "Não vou repetir nenhum nesta sessão. ❤️"
        )
        return

    PARTIDAS[chat_id] = {"desafio": desafio, "dicas_usadas": 0}
    await context.bot.send_message(chat_id, formatar_desafio(desafio))


async def emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id in PARTIDAS:
        await update.effective_message.reply_text(
            "Já existe um desafio Emoji em andamento! Tente adivinhar ou use /pular."
        )
        return
    await iniciar_rodada(chat_id, context)


async def dica(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)
    if not partida:
        await update.effective_message.reply_text("Não tem nenhum desafio Emoji ativo!")
        return

    usadas = partida["dicas_usadas"]
    if usadas >= 3:
        await update.effective_message.reply_text("Você já usou as três dicas deste desafio! 😅")
        return

    texto = partida["desafio"]["dicas"][usadas]
    partida["dicas_usadas"] += 1
    await update.effective_message.reply_text(f"💡 DICA {usadas + 1}/3:\n\n{texto}")


async def pular(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)
    if not partida:
        await update.effective_message.reply_text("Não tem nenhum desafio Emoji ativo!")
        return

    resposta = partida["desafio"]["resposta"]
    await update.effective_message.reply_text(f"⏭️ Desafio pulado! A resposta era: {resposta}")
    PARTIDAS.pop(chat_id, None)
    await iniciar_rodada(chat_id, context)


async def receber_resposta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_chat:
        return

    usuario = update.effective_user
    if not usuario or usuario.is_bot:
        return

    chat_id = update.effective_chat.id
    partida = PARTIDAS.get(chat_id)
    if not partida:
        return

    texto = update.message.text
    if not texto or texto.startswith("/"):
        return

    desafio = partida["desafio"]
    if not resposta_correta(texto, desafio):
        return

    dicas_usadas = partida["dicas_usadas"]
    pontos = {0: 30, 1: 20, 2: 10, 3: 5}[dicas_usadas]
    nome = usuario.full_name

    try:
        import estado
        estado.adicionar_pontos(chat_id, usuario.id, nome, pontos)
    except Exception:
        logger.exception("Não foi possível adicionar pontos ao ranking.")

    # Remove a rodada antes de responder, evitando dois vencedores simultâneos.
    PARTIDAS.pop(chat_id, None)

    await update.message.reply_text(
        f"🎉 ACERTOU!\n\n"
        f"🏆 {nome} descobriu a resposta!\n"
        f"✅ Resposta: {desafio['resposta']}\n"
        f"⭐ +{pontos} pontos!"
    )
    await iniciar_rodada(chat_id, context)


def resetar_historico(chat_id: int = None):
    """Limpa o histórico de um grupo ou, sem argumento, de todos os grupos."""
    if chat_id is None:
        DESAFIOS_USADOS.clear()
        PARTIDAS.clear()
    else:
        DESAFIOS_USADOS.pop(chat_id, None)
        PARTIDAS.pop(chat_id, None)


def registrar(
    app: Application,
    registrar_inicio: bool = True,
    registrar_pular: bool = True,
    registrar_respostas: bool = True,
):
    """Registra os handlers do Emoji.

    No MINDSHADE integrado, main.py controla o jogo ativo e registra
    /emoji, /pular e as mensagens do grupo de forma centralizada.
    Os parâmetros permitem evitar comandos/handlers duplicados.
    Por padrão, mantém o comportamento antigo para uso independente.
    """
    if registrar_inicio:
        app.add_handler(CommandHandler("emoji", emoji))

    if registrar_pular:
        app.add_handler(CommandHandler("pular", pular))

    if registrar_respostas:
        app.add_handler(
            MessageHandler(
                filters.TEXT & filters.ChatType.GROUPS & ~filters.COMMAND,
                receber_resposta
            )
        )
