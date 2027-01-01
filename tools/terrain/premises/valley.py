"""Outlying registered neighborhoods using the common Vegas materials."""

from . import districts


def add(layer, survey, root):
    return districts.add(layer, survey, root, districts.EXTRA)
