# -*- coding: utf-8 -*-
"""
config.py — Configurações centrais do bot Pétalas Doces.

Cargos e categoria de voz são localizados/criados POR NOME (não por ID) —
rode o comando `/configurar_servidor` uma vez (como admin) depois de
convidar o bot, e ele cria tudo sozinho. Ajuste só o que quiser mudar
de comportamento aqui embaixo.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Discord — credenciais (ficam no .env, não aqui)
# ---------------------------------------------------------------------------
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0")) or None  # opcional: acelera o sync de slash commands

# ---------------------------------------------------------------------------
# Fila / partida
# ---------------------------------------------------------------------------
TEAM_SIZE = 5                 # jogadoras por time
QUEUE_SIZE = TEAM_SIZE * 2    # tamanho total da fila (10)
STARTING_ELO = 1000           # ELO inicial de quem nunca informou o próprio ELO
K_FACTOR = 32                 # "sensibilidade" do ajuste de ELO por partida

# ---------------------------------------------------------------------------
# Canais de voz — nomes usados para localizar/criar categoria e canais
# ---------------------------------------------------------------------------
CATEGORY_NAME = "🌸 Personalizadas"
TEAM_A_EMOJI = "⚔️"
TEAM_B_EMOJI = "🛡️"

# ---------------------------------------------------------------------------
# Mapas disponíveis para votação
# ---------------------------------------------------------------------------
MAP_POOL = [
    "Ascent", "Bind", "Haven", "Split", "Lotus",
    "Sunset", "Icebox", "Abyss", "Pearl",
]
MAP_VOTE_OPTIONS = 4          # quantos mapas entram na votação de cada partida
MAP_VOTE_SECONDS = 30         # duração da votação de mapa

# ---------------------------------------------------------------------------
# Ranks temáticos — Pétalas Doces
# min/max são faixas de ELO. O cargo correspondente é localizado/criado
# pelo NOME — rode /configurar_servidor para criar os 9 automaticamente.
# ---------------------------------------------------------------------------
RANKS = [
    {"nome": "Brotinho",           "min": 0,    "max": 599,    "cor": 0xBFE6D9},
    {"nome": "Botão de Açúcar",    "min": 600,  "max": 799,    "cor": 0xF6C9DD},
    {"nome": "Pétala",             "min": 800,  "max": 999,    "cor": 0xEB94BB},
    {"nome": "Florzinha",          "min": 1000, "max": 1199,   "cor": 0xFBD7B6},
    {"nome": "Buquê Doce",         "min": 1200, "max": 1399,   "cor": 0xD9C8EA},
    {"nome": "Jardim Secreto",     "min": 1400, "max": 1599,   "cor": 0xB98FBE},
    {"nome": "Confete de Pétalas", "min": 1600, "max": 1799,   "cor": 0xF2A6C6},
    {"nome": "Estrela do Jardim",  "min": 1800, "max": 1999,   "cor": 0xE7C27A},
    {"nome": "Pétala Dourada",     "min": 2000, "max": 999999, "cor": 0xE9C77A},
]


def rank_by_elo(elo: int) -> dict:
    """Retorna o dicionário do rank correspondente a um valor de ELO."""
    for rank in RANKS:
        if rank["min"] <= elo <= rank["max"]:
            return rank
    return RANKS[0]


# ---------------------------------------------------------------------------
# Moderação — cargo que pode validar/desempatar resultados contestados.
# Localizado por NOME. Crie um cargo com esse nome no servidor (ou mude
# o valor abaixo para o nome do cargo de moderação que você já usa).
# ---------------------------------------------------------------------------
MODERATOR_ROLE_NAME = "Moderação"

# ---------------------------------------------------------------------------
# Banco de dados
# ---------------------------------------------------------------------------
DATABASE_PATH = os.getenv("DATABASE_PATH", "petalas_doces.db")
