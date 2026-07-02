# -*- coding: utf-8 -*-
"""
utils/match_state.py — Estado da fila e da partida ativa.

Guardado em memória (não precisa de banco de dados aqui): se o bot
reiniciar no meio de uma partida, a fila é perdida — o que é aceitável
para esse tipo de bot. O que importa persistir (ELO, vitórias) já está
no SQLite (database.py).
"""

from dataclasses import dataclass, field

from database import Jogadora


@dataclass
class Partida:
    id: int                      # id da linha em `partidas` no banco
    guild_id: int
    time_a: list[Jogadora]
    time_b: list[Jogadora]
    elo_time_a: int
    elo_time_b: int
    capitao_a: int                # discord_id
    capitao_b: int                # discord_id
    mapa: str | None = None
    canal_voz_a_id: int | None = None
    canal_voz_b_id: int | None = None
    confirmacoes: dict[int, str] = field(default_factory=dict)  # discord_id -> 'A'|'B'
    finalizada: bool = False

    def todas_jogadoras(self) -> list[Jogadora]:
        return self.time_a + self.time_b

    def time_de(self, discord_id: int) -> str | None:
        if any(j.discord_id == discord_id for j in self.time_a):
            return "A"
        if any(j.discord_id == discord_id for j in self.time_b):
            return "B"
        return None


class GerenciadorDeEstado:
    """Mantém a fila e a partida ativa de cada servidor (guild)."""

    def __init__(self):
        self._filas: dict[int, list[Jogadora]] = {}
        self._partidas_ativas: dict[int, Partida] = {}

    # ------------------------------------------------------------------
    # Fila
    # ------------------------------------------------------------------
    def get_fila(self, guild_id: int) -> list[Jogadora]:
        return self._filas.setdefault(guild_id, [])

    def entrar_na_fila(self, guild_id: int, jogadora: Jogadora) -> bool:
        fila = self.get_fila(guild_id)
        if any(j.discord_id == jogadora.discord_id for j in fila):
            return False
        fila.append(jogadora)
        return True

    def sair_da_fila(self, guild_id: int, discord_id: int) -> bool:
        fila = self.get_fila(guild_id)
        tamanho_antes = len(fila)
        self._filas[guild_id] = [j for j in fila if j.discord_id != discord_id]
        return len(self._filas[guild_id]) < tamanho_antes

    def limpar_fila(self, guild_id: int):
        self._filas[guild_id] = []

    # ------------------------------------------------------------------
    # Partida ativa
    # ------------------------------------------------------------------
    def get_partida_ativa(self, guild_id: int) -> Partida | None:
        return self._partidas_ativas.get(guild_id)

    def iniciar_partida(self, guild_id: int, partida: Partida):
        self._partidas_ativas[guild_id] = partida

    def encerrar_partida(self, guild_id: int):
        self._partidas_ativas.pop(guild_id, None)


# Instância única compartilhada por todos os cogs do bot.
estado = GerenciadorDeEstado()
