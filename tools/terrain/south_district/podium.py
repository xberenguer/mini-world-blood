"""Mandalay low roof. Mask physical glazing separately from the tower cast."""

import numpy as np


def finish(m, e, n):
    # Work in the surveyed 60 cm grid. None of these shapes receives
    # colour from the day the photograph was taken. The long white membrane
    # to the west of the north wing is in deep shadow in the 2024 source.
    x = (e + 520.0) / 0.6
    y = (1156.0 - n) / 0.6
    grey = ((x > 1062) & (y < 584)) | ((x > 1095) & (x < 1165) & (y < 686))
    grey |= ((x < 1138) & (y > 845)) | ((x > 1390) & (y > 1000))
    m[grey] = 12

    # Copper-coloured strip at the east side of the crossing.
    m[(x > 1251) & (x < 1272) & (y > 528) & (y < 584)] = 15
    # The square-ended and octagonal roof lights have separate curbs.
    a, b = abs(x - 1163.5), abs(y - 404)
    d = np.maximum(np.maximum(a, b), (a + b) * 0.70710678)
    m[d < 19.6] = 16
    m[d < 15.6] = 17
    m[(d < 15.6) & (np.minimum(a, b) < 1.6)] = 18
    a, b = abs(x - 1181.5), abs(y - 567.5)
    m[(a < 22) & (b < 15)] = 16
    m[(a < 18.5) & (b < 11.3)] = 17
    m[(a < 18.5) & (b < 11.3) & (np.minimum(b, abs(a + b - 18.5)) < 1.5)] = 18
    # Paired smaller lights on either side and one by the arena link.
    for cx, cy, angle, radius in (
        (1224, 312, 0, 5.4),
        (1224, 327, 0, 5.4),
        (1169, 479, 26, 5.7),
        (1177, 495, 26, 5.7),
        (1135, 896, 28, 7.5),
    ):
        a, b = x - cx, y - cy
        t = np.deg2rad(angle)
        mask = np.maximum(abs(a * np.cos(t) - b * np.sin(t)), abs(a * np.sin(t) + b * np.cos(t)))
        m[mask < radius + 2.2] = 16
        m[mask < radius] = 17
