# -*- coding: utf-8 -*-
"""
utils/elo.py — Cálculo de ELO após uma partida (base: sistema de xadrez).

Cada lado é tratado como um único "jogador" cujo rating é a média do
time. O time favorito ganha pouco se vencer (era esperado) e perde
bastante se perder (surpresa). O azarão é o oposto.
"""

import config


def expectativa(elo_time: int, elo_adversario: int) -> float:
    """Probabilidade esperada de vitória do time, entre 0 e 1."""
    return 1 / (1 + 10 ** ((elo_adversario - elo_time) / 400))


def novo_elo_time(elo_time: int, elo_adversario: int, venceu: bool,
                   k: int = config.K_FACTOR) -> int:
    """Calcula o novo ELO do time (aplicado igualmente a cada jogadora)."""
    resultado_real = 1.0 if venceu else 0.0
    esperado = expectativa(elo_time, elo_adversario)
    delta = round(k * (resultado_real - esperado))
    return elo_time + delta


def calcular_novos_elos(elo_media_a: int, elo_media_b: int, vencedor: str) -> tuple[int, int]:
    """
    Recebe a média de ELO de cada time e quem venceu ('A' ou 'B').
    Retorna (delta_time_a, delta_time_b) — a variação de pontos que
    cada jogadora daquele time deve receber.
    """
    venceu_a = vencedor == "A"
    novo_a = novo_elo_time(elo_media_a, elo_media_b, venceu_a)
    novo_b = novo_elo_time(elo_media_b, elo_media_a, not venceu_a)

    delta_a = novo_a - elo_media_a
    delta_b = novo_b - elo_media_b
    return delta_a, delta_b
