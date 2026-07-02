# -*- coding: utf-8 -*-
"""
utils/balance.py — Balanceamento de times por ELO.

Com 10 jogadoras, existem C(10,5) = 252 formas de dividir em dois times
de 5. Testar todas elas (força bruta) é trivial computacionalmente e
garante o menor desequilíbrio de ELO possível entre os dois lados.
"""

from itertools import combinations
from dataclasses import dataclass

from database import Jogadora


@dataclass
class ResultadoBalanceamento:
    time_a: list[Jogadora]
    time_b: list[Jogadora]
    elo_time_a: int
    elo_time_b: int
    diferenca: int


def balancear_times(jogadoras: list[Jogadora]) -> ResultadoBalanceamento:
    """
    Recebe exatamente 10 jogadoras (cada uma já com seu ELO autodeclarado
    ou calculado pelo histórico) e devolve a divisão em dois times de 5
    que minimiza a diferença de ELO total entre os lados.
    """
    if len(jogadoras) != 10:
        raise ValueError(f"Esperava 10 jogadoras, recebi {len(jogadoras)}")

    melhor: ResultadoBalanceamento | None = None

    # Fixamos a primeira jogadora sempre no "time A" candidato para não
    # gerar combinações espelhadas (A/B e B/A contando como diferentes).
    ancora, resto = jogadoras[0], jogadoras[1:]

    for combo in combinations(resto, 4):
        time_a = (ancora, *combo)
        ids_a = {j.discord_id for j in time_a}
        time_b = tuple(j for j in jogadoras if j.discord_id not in ids_a)

        elo_a = sum(j.elo for j in time_a)
        elo_b = sum(j.elo for j in time_b)
        diff = abs(elo_a - elo_b)

        if melhor is None or diff < melhor.diferenca:
            melhor = ResultadoBalanceamento(
                time_a=list(time_a), time_b=list(time_b),
                elo_time_a=elo_a, elo_time_b=elo_b, diferenca=diff,
            )

    return melhor
