"""Cached control textures; custom skins never replace another device's defaults."""
from functools import lru_cache

import pygame


@lru_cache(maxsize=64)
def load_texture(path, size):
    image = pygame.image.load(str(path))
    scale = min(size[0] / image.get_width(), size[1] / image.get_height())
    scaled = pygame.transform.smoothscale(
        image, (max(1, round(image.get_width() * scale)),
                max(1, round(image.get_height() * scale)))
    )
    canvas = pygame.Surface(size, pygame.SRCALPHA)
    canvas.blit(scaled, scaled.get_rect(center=canvas.get_rect().center))
    return canvas
