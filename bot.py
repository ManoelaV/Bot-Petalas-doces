# -*- coding: utf-8 -*-
"""
utils/voice.py — Criação automática de canais de voz por time e
movimentação das jogadoras. Os canais são apagados ao fim da partida.

A categoria (config.CATEGORY_NAME) é localizada por nome e criada
automaticamente na primeira vez que for necessária.
"""

import discord

import config
from utils.match_state import Partida


async def _garantir_categoria(guild: discord.Guild) -> discord.CategoryChannel:
    categoria = discord.utils.get(guild.categories, name=config.CATEGORY_NAME)
    if categoria is None:
        categoria = await guild.create_category(
            config.CATEGORY_NAME, reason="Configuração do organizador de personalizadas"
        )
    return categoria


async def criar_canais_e_mover(guild: discord.Guild, partida: Partida) -> None:
    """Cria dois canais de voz temporários e move cada jogadora para o
    canal do seu time (se ela já estiver em algum canal de voz)."""
    categoria = await _garantir_categoria(guild)

    canal_a = await guild.create_voice_channel(
        name=f"{config.TEAM_A_EMOJI} Time A — Partida #{partida.id}",
        category=categoria,
    )
    canal_b = await guild.create_voice_channel(
        name=f"{config.TEAM_B_EMOJI} Time B — Partida #{partida.id}",
        category=categoria,
    )
    partida.canal_voz_a_id = canal_a.id
    partida.canal_voz_b_id = canal_b.id

    for jogadora in partida.time_a:
        membro = guild.get_member(jogadora.discord_id)
        if membro and membro.voice:
            await membro.move_to(canal_a, reason="Início de partida — Time A")

    for jogadora in partida.time_b:
        membro = guild.get_member(jogadora.discord_id)
        if membro and membro.voice:
            await membro.move_to(canal_b, reason="Início de partida — Time B")


async def limpar_canais(guild: discord.Guild, partida: Partida) -> None:
    """Remove os canais de voz temporários ao final da partida."""
    for canal_id in (partida.canal_voz_a_id, partida.canal_voz_b_id):
        if canal_id is None:
            continue
        canal = guild.get_channel(canal_id)
        if canal is not None:
            try:
                await canal.delete(reason="Partida finalizada")
            except discord.HTTPException:
                pass
