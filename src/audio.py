"""Efeitos sonoros simples gerados por código, sem arquivos externos."""

from array import array
import math

import pygame


VOLUMES = {0: 0.0, 1: 0.28, 2: 0.55}


def criar_tom(frequencia, duracao=0.09, volume=0.55, tipo="seno"):
    """Cria um efeito curto em memória usando uma onda matemática."""
    taxa = 44100
    quantidade = max(1, int(taxa * duracao))
    amostras = array("h")

    for indice in range(quantidade):
        tempo = indice / taxa
        fase = math.tau * frequencia * tempo
        onda = math.sin(fase) if tipo == "seno" else (1.0 if math.sin(fase) >= 0 else -1.0)
        # Envelope curto evita estalos no começo e no fim do som.
        ataque = min(1.0, indice / max(1, quantidade * 0.08))
        queda = max(0.0, 1.0 - indice / quantidade)
        valor = int(32767 * volume * onda * ataque * queda)
        amostras.append(valor)
        amostras.append(valor)

    return pygame.mixer.Sound(buffer=amostras.tobytes())


def inicializar_sons():
    """Inicializa o mixer e devolve o catálogo; falhas não impedem o jogo."""
    try:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        return {
            "tiro": criar_tom(760, 0.055, 0.32, "quadrada"),
            "acerto": criar_tom(420, 0.075, 0.42),
            "bonus": criar_tom(1040, 0.16, 0.45),
            "dano": criar_tom(115, 0.24, 0.58, "quadrada"),
            "onda": criar_tom(620, 0.18, 0.42),
            "perigo": criar_tom(250, 0.09, 0.34, "quadrada"),
            "vitoria": criar_tom(880, 0.28, 0.42),
        }
    except pygame.error:
        return {}


def tocar(sons, nome, nivel_volume=1):
    """Toca um efeito no nível 0 (mudo), 1 (normal) ou 2 (alto)."""
    som = sons.get(nome)
    volume = VOLUMES.get(nivel_volume, VOLUMES[1])
    if som is not None and volume > 0:
        som.set_volume(volume)
        som.play()

