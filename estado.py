"""
Gerenciamento seguro das pontuações do MINDSHADE.

Mantém o formato de dados já utilizado pelo bot:
{
    "chat_id": {
        "user_id": {
            "nome": "Nome do jogador",
            "pontos": 10
        }
    }
}
"""

import json
import os
import tempfile
import threading
from pathlib import Path


# O arquivo fica na pasta do projeto, como no estado.py original.
ARQUIVO = Path(__file__).resolve().parent / "pontuacoes.json"

# Protege leitura, alteração e gravação quando handlers rodam simultaneamente.
_LOCK = threading.RLock()


def _pontos_validos(valor):
    """Aceita somente pontuações inteiras (bool não é aceito como inteiro)."""
    return isinstance(valor, int) and not isinstance(valor, bool)


def _normalizar_dados(dados_brutos):
    """
    Filtra registros inválidos sem descartar grupos e jogadores válidos.
    O formato salvo continua compatível com o estado.py anterior.
    """
    if not isinstance(dados_brutos, dict):
        return {}

    resultado = {}

    for chat_id, jogadores in dados_brutos.items():
        if not isinstance(jogadores, dict):
            continue

        grupo_limpo = {}

        for user_id, jogador in jogadores.items():
            if not isinstance(jogador, dict):
                continue

            nome = jogador.get("nome")
            pontos = jogador.get("pontos")

            if not isinstance(nome, str):
                nome = str(nome) if nome is not None else "Jogador"

            if not _pontos_validos(pontos):
                continue

            grupo_limpo[str(user_id)] = {
                "nome": nome,
                "pontos": pontos,
            }

        resultado[str(chat_id)] = grupo_limpo

    return resultado


def carregar_dados():
    """Carrega pontuações; se o arquivo não existir ou estiver inválido, retorna {}."""
    try:
        with _LOCK:
            with ARQUIVO.open("r", encoding="utf-8") as arquivo:
                dados_brutos = json.load(arquivo)
            return _normalizar_dados(dados_brutos)

    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, UnicodeDecodeError, OSError, TypeError, ValueError):
        return {}


# Mantém a variável global existente para compatibilidade com os outros módulos.
dados = carregar_dados()


def salvar_dados():
    """
    Salva de forma atômica: escreve um arquivo temporário e depois o substitui.
    Assim, uma interrupção durante a gravação não deixa um JSON pela metade.
    """
    with _LOCK:
        dados_limpos = _normalizar_dados(dados)
        pasta = ARQUIVO.parent
        temporario = None

        try:
            pasta.mkdir(parents=True, exist_ok=True)

            # O temporário fica na mesma pasta para que os.replace seja atômico.
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=str(pasta),
                prefix=f".{ARQUIVO.name}.",
                suffix=".tmp",
                delete=False,
            ) as arquivo:
                temporario = arquivo.name
                json.dump(
                    dados_limpos,
                    arquivo,
                    ensure_ascii=False,
                    indent=4,
                )
                arquivo.flush()
                os.fsync(arquivo.fileno())

            os.replace(temporario, ARQUIVO)
            temporario = None

            # Mantém o dicionário global e suas referências atualizados.
            dados.clear()
            dados.update(dados_limpos)

        finally:
            if temporario and os.path.exists(temporario):
                try:
                    os.remove(temporario)
                except OSError:
                    pass


def adicionar_pontos(chat_id, user_id, nome, pontos):
    """Adiciona pontos a um jogador dentro do grupo indicado."""
    if not _pontos_validos(pontos):
        raise ValueError("A quantidade de pontos precisa ser um número inteiro.")

    grupo = str(chat_id)
    usuario = str(user_id)
    nome = str(nome) if nome is not None else "Jogador"

    with _LOCK:
        # Revalida o estado em memória antes de alterar.
        dados_limpos = _normalizar_dados(dados)
        dados.clear()
        dados.update(dados_limpos)

        if grupo not in dados:
            dados[grupo] = {}

        jogador = dados[grupo].get(usuario)

        if not isinstance(jogador, dict):
            jogador = {"nome": nome, "pontos": 0}
            dados[grupo][usuario] = jogador

        pontuacao_atual = jogador.get("pontos", 0)
        if not _pontos_validos(pontuacao_atual):
            pontuacao_atual = 0

        jogador["nome"] = nome
        jogador["pontos"] = pontuacao_atual + pontos

        salvar_dados()


def obter_pontos(chat_id, user_id):
    """Retorna a pontuação do jogador no grupo; retorna zero se não existir."""
    grupo = str(chat_id)
    usuario = str(user_id)

    with _LOCK:
        jogadores = dados.get(grupo, {})
        if not isinstance(jogadores, dict):
            return 0

        jogador = jogadores.get(usuario)
        if not isinstance(jogador, dict):
            return 0

        pontos = jogador.get("pontos", 0)
        return pontos if _pontos_validos(pontos) else 0


def obter_ranking(chat_id):
    """Retorna o ranking do grupo no formato esperado pelo bot."""
    grupo = str(chat_id)

    with _LOCK:
        jogadores = dados.get(grupo, {})
        if not isinstance(jogadores, dict):
            return []

        ranking_valido = []

        for user_id, jogador in jogadores.items():
            if not isinstance(jogador, dict):
                continue

            pontos = jogador.get("pontos")
            if not _pontos_validos(pontos):
                continue

            nome = jogador.get("nome")
            if not isinstance(nome, str):
                nome = str(nome) if nome is not None else "Jogador"

            ranking_valido.append(
                {
                    "user_id": str(user_id),
                    "nome": nome,
                    "pontos": pontos,
                }
            )

        ranking_valido.sort(key=lambda jogador: jogador["pontos"], reverse=True)
        return ranking_valido


def zerar_pontos(chat_id):
    """Zera somente a pontuação do grupo indicado."""
    grupo = str(chat_id)

    with _LOCK:
        dados[grupo] = {}
        salvar_dados()
