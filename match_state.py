# -*- coding: utf-8 -*-
"""
database.py — Camada de acesso ao banco de dados (SQLite).

Guarda o ELO e as estatísticas de cada jogadora, além do histórico de
partidas. SQLite é suficiente para um servidor de Discord — se o projeto
crescer muito, pode trocar por PostgreSQL sem mudar a interface daqui.
"""

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass

import config


@dataclass
class Jogadora:
    discord_id: int
    nome: str
    elo: int
    vitorias: int
    derrotas: int
    riot_id: str | None = None


class Database:
    def __init__(self, path: str = config.DATABASE_PATH):
        self.path = path
        self._criar_tabelas()

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _criar_tabelas(self):
        with self._conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jogadoras (
                    discord_id INTEGER PRIMARY KEY,
                    nome       TEXT NOT NULL,
                    elo        INTEGER NOT NULL DEFAULT 1000,
                    vitorias   INTEGER NOT NULL DEFAULT 0,
                    derrotas   INTEGER NOT NULL DEFAULT 0,
                    riot_id    TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS partidas (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    mapa          TEXT,
                    time_a        TEXT NOT NULL,   -- IDs separados por vírgula
                    time_b        TEXT NOT NULL,
                    elo_time_a    INTEGER NOT NULL,
                    elo_time_b    INTEGER NOT NULL,
                    vencedor      TEXT,             -- 'A', 'B' ou NULL (em aberto)
                    criada_em     TEXT DEFAULT (datetime('now')),
                    finalizada_em TEXT
                )
            """)

    # ------------------------------------------------------------------
    # Jogadoras
    # ------------------------------------------------------------------
    def get_ou_criar_jogadora(self, discord_id: int, nome: str,
                               elo_informado: int | None = None) -> Jogadora:
        """
        Busca a jogadora no banco. Se não existir, cria com o ELO
        informado por ela mesma (ou o padrão, se não informou nada).
        Isso implementa o balanceamento por "autodeclaração de ELO".
        """
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM jogadoras WHERE discord_id = ?", (discord_id,)
            ).fetchone()

            if row is None:
                elo_inicial = elo_informado if elo_informado is not None else config.STARTING_ELO
                conn.execute(
                    "INSERT INTO jogadoras (discord_id, nome, elo) VALUES (?, ?, ?)",
                    (discord_id, nome, elo_inicial),
                )
                return Jogadora(discord_id, nome, elo_inicial, 0, 0)

            return Jogadora(
                discord_id=row["discord_id"], nome=row["nome"], elo=row["elo"],
                vitorias=row["vitorias"], derrotas=row["derrotas"], riot_id=row["riot_id"],
            )

    def get_jogadora(self, discord_id: int) -> Jogadora | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM jogadoras WHERE discord_id = ?", (discord_id,)
            ).fetchone()
            if row is None:
                return None
            return Jogadora(
                discord_id=row["discord_id"], nome=row["nome"], elo=row["elo"],
                vitorias=row["vitorias"], derrotas=row["derrotas"], riot_id=row["riot_id"],
            )

    def set_elo_manual(self, discord_id: int, novo_elo: int):
        """Permite que a jogadora atualize o ELO autodeclarado (ex.: /setelo)."""
        with self._conn() as conn:
            conn.execute(
                "UPDATE jogadoras SET elo = ? WHERE discord_id = ?",
                (novo_elo, discord_id),
            )

    def atualizar_resultado(self, discord_id: int, novo_elo: int, venceu: bool):
        with self._conn() as conn:
            campo = "vitorias" if venceu else "derrotas"
            conn.execute(
                f"UPDATE jogadoras SET elo = ?, {campo} = {campo} + 1 WHERE discord_id = ?",
                (novo_elo, discord_id),
            )

    # ------------------------------------------------------------------
    # Partidas
    # ------------------------------------------------------------------
    def criar_partida(self, time_a: list[int], time_b: list[int],
                       elo_time_a: int, elo_time_b: int, mapa: str | None = None) -> int:
        with self._conn() as conn:
            cursor = conn.execute(
                """INSERT INTO partidas (mapa, time_a, time_b, elo_time_a, elo_time_b)
                   VALUES (?, ?, ?, ?, ?)""",
                (mapa, ",".join(map(str, time_a)), ",".join(map(str, time_b)),
                 elo_time_a, elo_time_b),
            )
            return cursor.lastrowid

    def definir_mapa(self, partida_id: int, mapa: str):
        with self._conn() as conn:
            conn.execute("UPDATE partidas SET mapa = ? WHERE id = ?", (mapa, partida_id))

    def finalizar_partida(self, partida_id: int, vencedor: str):
        with self._conn() as conn:
            conn.execute(
                "UPDATE partidas SET vencedor = ?, finalizada_em = datetime('now') WHERE id = ?",
                (vencedor, partida_id),
            )

    def get_partida(self, partida_id: int) -> sqlite3.Row | None:
        with self._conn() as conn:
            return conn.execute(
                "SELECT * FROM partidas WHERE id = ?", (partida_id,)
            ).fetchone()
