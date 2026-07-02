# -*- coding: utf-8 -*-
"""
cogs/personalizadas.py — Comandos principais do organizador de
personalizadas: /entrar, /sair, /fila, /resultado.

Fluxo:
  1. /entrar [elo] — jogadora entra na fila, informando seu próprio ELO
     (autodeclarado) na primeira vez. Da segunda vez em diante, o bot já
     usa o ELO salvo no banco (que evolui com os resultados das partidas).
  2. Quando a fila bate 10, o bot forma os times automaticamente
     (balanceamento por ELO), cria os canais de voz, move as jogadoras
     e abre a votação de mapa.
  3. Ao fim da partida, os dois capitãs usam /resultado para dizer quem
     venceu. O resultado só é confirmado quando AMBOS os capitães
     concordam — isso evita que uma jogadora sozinha "trapaceie" o
     resultado a favor do próprio time.
"""

import discord
from discord import app_commands
from discord.ext import commands

import config
from database import Database
from utils.balance import balancear_times
from utils.elo import calcular_novos_elos
from utils.mapvote import VotacaoDeMapa
from utils.match_state import Partida, estado
from utils.roles import atualizar_cargo_rank, eh_moderador
from utils.voice import criar_canais_e_mover, limpar_canais


class Personalizadas(commands.Cog):
    def __init__(self, bot: commands.Bot, db: Database):
        self.bot = bot
        self.db = db

    # ------------------------------------------------------------------
    # /entrar — entra na fila, com ELO autodeclarado opcional
    # ------------------------------------------------------------------
    @app_commands.command(name="entrar", description="Entra na fila da personalizada")
    @app_commands.describe(elo="Seu ELO/rank estimado (só é usado na sua primeira vez)")
    async def entrar(self, interaction: discord.Interaction, elo: int | None = None):
        guild_id = interaction.guild_id

        if estado.get_partida_ativa(guild_id) is not None:
            await interaction.response.send_message(
                "Já existe uma partida em andamento neste servidor. Aguarde ela terminar.",
                ephemeral=True,
            )
            return

        if elo is not None and not (0 <= elo <= 3000):
            await interaction.response.send_message(
                "Informe um ELO entre 0 e 3000 (ex.: 1200).", ephemeral=True
            )
            return

        jogadora = self.db.get_ou_criar_jogadora(
            discord_id=interaction.user.id,
            nome=interaction.user.display_name,
            elo_informado=elo,
        )

        adicionou = estado.entrar_na_fila(guild_id, jogadora)
        if not adicionou:
            await interaction.response.send_message("Você já está na fila!", ephemeral=True)
            return

        fila = estado.get_fila(guild_id)
        rank_atual = config.rank_by_elo(jogadora.elo)["nome"]

        await interaction.response.send_message(
            f"🌸 {interaction.user.mention} entrou na fila "
            f"(ELO: **{jogadora.elo}** · Rank: **{rank_atual}**) "
            f"— {len(fila)}/{config.QUEUE_SIZE}"
        )

        if len(fila) == config.QUEUE_SIZE:
            await self._iniciar_partida(interaction, fila.copy())

    # ------------------------------------------------------------------
    # /sair — sai da fila
    # ------------------------------------------------------------------
    @app_commands.command(name="sair", description="Sai da fila da personalizada")
    async def sair(self, interaction: discord.Interaction):
        saiu = estado.sair_da_fila(interaction.guild_id, interaction.user.id)
        if saiu:
            await interaction.response.send_message(f"{interaction.user.mention} saiu da fila.")
        else:
            await interaction.response.send_message("Você não estava na fila.", ephemeral=True)

    # ------------------------------------------------------------------
    # /fila — mostra o status atual
    # ------------------------------------------------------------------
    @app_commands.command(name="fila", description="Mostra quem está na fila agora")
    async def fila(self, interaction: discord.Interaction):
        jogadoras = estado.get_fila(interaction.guild_id)
        if not jogadoras:
            await interaction.response.send_message("A fila está vazia. Use `/entrar` para começar!")
            return

        linhas = [f"• {j.nome} — ELO {j.elo}" for j in jogadoras]
        texto = "\n".join(linhas)
        await interaction.response.send_message(
            f"**Fila atual ({len(jogadoras)}/{config.QUEUE_SIZE}):**\n{texto}"
        )

    # ------------------------------------------------------------------
    # Formação da partida (chamada internamente ao encher a fila)
    # ------------------------------------------------------------------
    async def _iniciar_partida(self, interaction: discord.Interaction, jogadoras: list):
        estado.limpar_fila(interaction.guild_id)

        resultado = balancear_times(jogadoras)

        # Capitã = jogadora de maior ELO em cada time — ela é quem terá
        # permissão para reportar o resultado da partida.
        capitao_a = max(resultado.time_a, key=lambda j: j.elo)
        capitao_b = max(resultado.time_b, key=lambda j: j.elo)

        partida_id = self.db.criar_partida(
            time_a=[j.discord_id for j in resultado.time_a],
            time_b=[j.discord_id for j in resultado.time_b],
            elo_time_a=resultado.elo_time_a,
            elo_time_b=resultado.elo_time_b,
        )

        partida = Partida(
            id=partida_id,
            guild_id=interaction.guild_id,
            time_a=resultado.time_a,
            time_b=resultado.time_b,
            elo_time_a=resultado.elo_time_a,
            elo_time_b=resultado.elo_time_b,
            capitao_a=capitao_a.discord_id,
            capitao_b=capitao_b.discord_id,
        )
        estado.iniciar_partida(interaction.guild_id, partida)

        nomes_a = ", ".join(j.nome for j in resultado.time_a)
        nomes_b = ", ".join(j.nome for j in resultado.time_b)

        embed = discord.Embed(
            title="🌷 Partida formada!",
            description=(
                f"Diferença de ELO entre os times: **{resultado.diferenca}**\n\n"
                f"**Time A** (ELO médio {resultado.elo_time_a // config.TEAM_SIZE}) — "
                f"capitã: {capitao_a.nome}\n{nomes_a}\n\n"
                f"**Time B** (ELO médio {resultado.elo_time_b // config.TEAM_SIZE}) — "
                f"capitã: {capitao_b.nome}\n{nomes_b}"
            ),
            color=discord.Color.from_rgb(235, 148, 187),  # rosa Pétalas Doces
        )
        await interaction.followup.send(embed=embed)

        # Canais de voz automáticos
        try:
            await criar_canais_e_mover(interaction.guild, partida)
        except discord.Forbidden:
            await interaction.followup.send(
                "⚠️ Não tenho permissão para criar/mover canais de voz. "
                "Peça a um moderador para conferir minhas permissões."
            )

        # Votação de mapa
        participantes_ids = {j.discord_id for j in partida.todas_jogadoras()}
        view = VotacaoDeMapa(participantes_ids)
        msg_votacao = await interaction.followup.send(
            "🗺️ **Votação de mapa!** Vocês têm "
            f"{config.MAP_VOTE_SECONDS} segundos para votar:",
            view=view,
            wait=True,
        )
        await view.wait()
        try:
            await msg_votacao.edit(view=view)  # reflete os botões desabilitados após o timeout
        except discord.HTTPException:
            pass

        mapa_escolhido = view.resultado or "a definir"
        self.db.definir_mapa(partida_id, mapa_escolhido)
        partida.mapa = mapa_escolhido
        await interaction.followup.send(f"🗺️ Mapa escolhido: **{mapa_escolhido}**. Boa sorte, pétalas!")

    # ------------------------------------------------------------------
    # /resultado — reporte de resultado com confirmação dupla
    # ------------------------------------------------------------------
    @app_commands.command(name="resultado", description="Reporta o resultado da partida atual")
    @app_commands.describe(vencedor="Qual time venceu?")
    @app_commands.choices(vencedor=[
        app_commands.Choice(name="Time A", value="A"),
        app_commands.Choice(name="Time B", value="B"),
    ])
    async def resultado(self, interaction: discord.Interaction, vencedor: app_commands.Choice[str]):
        partida = estado.get_partida_ativa(interaction.guild_id)
        if partida is None:
            await interaction.response.send_message("Não há partida ativa neste servidor.", ephemeral=True)
            return

        autor_id = interaction.user.id
        eh_moderadora = eh_moderador(interaction.user)
        eh_capitao = autor_id in (partida.capitao_a, partida.capitao_b)

        if not (eh_capitao or eh_moderadora):
            await interaction.response.send_message(
                "Só as capitãs dos dois times (ou um moderador) podem reportar o resultado.",
                ephemeral=True,
            )
            return

        # Moderador pode forçar o resultado imediatamente (desempate de disputa)
        if eh_moderadora:
            await self._finalizar_partida(interaction, partida, vencedor.value)
            return

        partida.confirmacoes[autor_id] = vencedor.value
        confirmou_a = partida.confirmacoes.get(partida.capitao_a)
        confirmou_b = partida.confirmacoes.get(partida.capitao_b)

        if confirmou_a is None or confirmou_b is None:
            await interaction.response.send_message(
                f"✅ Seu voto (**Time {vencedor.value}**) foi registrado. "
                "Aguardando a confirmação da outra capitã...",
            )
            return

        if confirmou_a != confirmou_b:
            await interaction.response.send_message(
                "⚠️ As capitãs informaram resultados diferentes! Chamando a "
                f"**{config.MODERATOR_ROLE_NAME}** para decidir com `/resultado`."
            )
            return

        await self._finalizar_partida(interaction, partida, confirmou_a)

    async def _finalizar_partida(self, interaction: discord.Interaction, partida: Partida, vencedor: str):
        delta_a, delta_b = calcular_novos_elos(
            partida.elo_time_a // config.TEAM_SIZE,
            partida.elo_time_b // config.TEAM_SIZE,
            vencedor,
        )

        linhas_resultado = []
        for jogadora in partida.time_a:
            novo_elo = jogadora.elo + delta_a
            self.db.atualizar_resultado(jogadora.discord_id, novo_elo, venceu=(vencedor == "A"))
            linhas_resultado.append(await self._linha_resultado(interaction, jogadora, novo_elo, delta_a))

        for jogadora in partida.time_b:
            novo_elo = jogadora.elo + delta_b
            self.db.atualizar_resultado(jogadora.discord_id, novo_elo, venceu=(vencedor == "B"))
            linhas_resultado.append(await self._linha_resultado(interaction, jogadora, novo_elo, delta_b))

        self.db.finalizar_partida(partida.id, vencedor)

        await limpar_canais(interaction.guild, partida)
        estado.encerrar_partida(interaction.guild_id)

        embed = discord.Embed(
            title=f"🏆 Time {vencedor} venceu!",
            description="\n".join(linhas_resultado),
            color=discord.Color.from_rgb(235, 148, 187),
        )
        await interaction.channel.send(embed=embed)

        if interaction.response.is_done():
            return
        await interaction.response.send_message("Resultado confirmado!", ephemeral=True)

    async def _linha_resultado(self, interaction: discord.Interaction, jogadora, novo_elo: int, delta: int) -> str:
        sinal = "+" if delta >= 0 else ""
        membro = interaction.guild.get_member(jogadora.discord_id)
        novo_rank = None
        if membro is not None:
            novo_rank = await atualizar_cargo_rank(membro, novo_elo)

        rank_txt = f" → **{novo_rank}**" if novo_rank else ""
        return f"• {jogadora.nome}: {jogadora.elo} → {novo_elo} ({sinal}{delta}){rank_txt}"


async def setup(bot: commands.Bot):
    # `bot.db` é injetado em bot.py antes de carregar este cog.
    await bot.add_cog(Personalizadas(bot, bot.db))
