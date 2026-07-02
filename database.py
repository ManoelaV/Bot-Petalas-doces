# -*- coding: utf-8 -*-
"""
cogs/admin.py — Comandos de configuração e administração.

/configurar_servidor — cria os 9 cargos de rank (se não existirem) com
                        as cores temáticas do Pétalas Doces. Rode uma
                        vez, como administradora, logo após convidar o
                        bot para o servidor.
/setelo               — corrige manualmente o ELO de uma jogadora
                         (útil se ela errou o ELO autodeclarado, ou
                         para ajustes de moderação).
"""

import discord
from discord import app_commands
from discord.ext import commands

import config
from database import Database
from utils.roles import atualizar_cargo_rank, garantir_cargos_de_rank


class Admin(commands.Cog):
    def __init__(self, bot: commands.Bot, db: Database):
        self.bot = bot
        self.db = db

    @app_commands.command(
        name="configurar_servidor",
        description="[Admin] Cria os 9 cargos de rank do Pétalas Doces, se ainda não existirem",
    )
    @app_commands.checks.has_permissions(manage_roles=True)
    async def configurar_servidor(self, interaction: discord.Interaction):
        await interaction.response.defer(thinking=True)
        cargos = await garantir_cargos_de_rank(interaction.guild)
        nomes = "\n".join(f"• {c.mention}" for c in cargos)
        await interaction.followup.send(
            f"🌸 Cargos configurados com sucesso!\n{nomes}\n\n"
            "Eles serão atribuídos automaticamente conforme o ELO de cada jogadora."
        )

    @app_commands.command(name="setelo", description="[Admin/Moderação] Ajusta manualmente o ELO de uma jogadora")
    @app_commands.describe(jogadora="Quem terá o ELO ajustado", novo_elo="Novo valor de ELO")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def setelo(self, interaction: discord.Interaction, jogadora: discord.Member, novo_elo: int):
        if not (0 <= novo_elo <= 5000):
            await interaction.response.send_message("Informe um ELO entre 0 e 5000.", ephemeral=True)
            return

        self.db.get_ou_criar_jogadora(jogadora.id, jogadora.display_name)
        self.db.set_elo_manual(jogadora.id, novo_elo)
        novo_rank = await atualizar_cargo_rank(jogadora, novo_elo)

        await interaction.response.send_message(
            f"✅ ELO de {jogadora.mention} ajustado para **{novo_elo}** (rank: **{novo_rank}**)."
        )

    @configurar_servidor.error
    @setelo.error
    async def _erro_permissao(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "Você precisa de permissão de **Gerenciar Cargos** para usar esse comando.",
                ephemeral=True,
            )
        else:
            raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot, bot.db))
