
import json
import os

ARQUIVO = "pontuacoes.json"

# Carrega as pontuações salvas
def carregar_dados():
    if not os.path.exists(ARQUIVO):
        return {}

    try:
        with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            return dados if isinstance(dados, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


dados = carregar_dados()


# Salva as pontuações
def salvar_dados():
    temporario = ARQUIVO + ".tmp"

    with open(temporario, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)

    os.replace(temporario, ARQUIVO)


# Adiciona pontos ao jogador
def adicionar_pontos(chat_id, user_id, nome, pontos):
    grupo = str(chat_id)
    usuario = str(user_id)

    if grupo not in dados:
        dados[grupo] = {}

    if usuario not in dados[grupo]:
        dados[grupo][usuario] = {
            "nome": nome,
            "pontos": 0
        }

    dados[grupo][usuario]["nome"] = nome
    dados[grupo][usuario]["pontos"] += pontos

    salvar_dados()


# Consulta os pontos de um jogador
def obter_pontos(chat_id, user_id):
    grupo = str(chat_id)
    usuario = str(user_id)

    jogador = dados.get(grupo, {}).get(usuario)

    if jogador is None:
        return 0

    return jogador["pontos"]


# Retorna o ranking do grupo
def obter_ranking(chat_id):
    grupo = str(chat_id)
    jogadores = dados.get(grupo, {})

    ranking = sorted(
        jogadores.items(),
        key=lambda item: item[1]["pontos"],
        reverse=True
    )

    return [
        {
            "user_id": user_id,
            "nome": jogador["nome"],
            "pontos": jogador["pontos"]
        }
        for user_id, jogador in ranking
    ]


# Zera a pontuação de todos os jogadores do grupo
def zerar_pontos(chat_id):
    grupo = str(chat_id)

    dados[grupo] = {}
    salvar_dados()
