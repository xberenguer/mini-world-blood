"""Make a silent 23 by 25 original film or player input from plain colors.

Use Python 3, NumPy and FFmpeg. No media, network or local artwork is read.
The registered west mesh hides 96 openings during projection.
"""
import argparse
import hashlib
import math
import struct
import subprocess
from pathlib import Path

import numpy as np

TAU = math.tau
cos, sin, sqrt, exp, atan2, abs_ = np.cos, np.sin, np.sqrt, np.exp, np.arctan2, np.abs


def rgb(c):
    return np.array((c >> 16, c >> 8 & 255, c & 255), float)


def sat(x):
    return np.clip(x, 0, 1)


def smooth(q):
    u = sat(q)
    return u * u * (3 - 2 * u)


def gate(t, a, b, fade=0.65):
    return smooth((t - a) / fade) * smooth((b - t) / fade)


def blend(c, d, k):
    return c + (d - c) * sat(k)[..., None]


def lit(c):
    return np.uint8(np.clip(c + .5, 0, 255))


def oval(u, v, a, b, soft=.7):
    return sat(.5 + (1 - sqrt((u / a)**2 + (v / b)**2)) * min(a, b) / soft)


def band(u, width):
    return sat(width + .5 - abs_(u))


def canvas(w, h):
    y, x = np.mgrid[:h, :w]
    return x + .5 - w / 2, y + .5 - h / 2


# A different luminous stroke passes through every gap. No glyphs or logo.
U, V = canvas(23, 25)
R = sqrt(U*U + V*V)
A = atan2(V, U)


def west(t):
    phase = t * TAU / 130
    x = U + .8 * sin(phase * 7)
    y = V - 3.4 * cos(phase * 4)
    r = sqrt(x*x + y*y)
    blue, white, mint = rgb(0x1661CE), rgb(0xE1F5FF), rgb(0x00D7B5)
    under = blend(rgb(0x030617), rgb(0x111950), .5 + .5*cos(phase*13 + V*.28))
    base = under + blue * (.4 * exp(-r*r / 67))[..., None]
    # The comet retracts to a pin and becomes a pair of spinning orbits.
    streak = (1 + cos(11*A + phase*26 + .05*R**2))**6 / 64
    breath = (R - (4 + 2*cos(phase*52)))
    q = exp(-.47 * (R - (16*t % 16))**2)
    light = base + white * (exp(-.068*R**2) + streak*(.17 + .65*q))[..., None]
    light = blend(light, white, band(breath, .98)*.78)
    if 7 < t < 25:
        y2 = V * (1.28 + .4*cos(t*1.5))
        ar = sqrt((U-2*sin(t))**2+y2**2)
        coil = band(abs_(ar - (8+1.5*cos(t))) - 2.4, .7)
        z = blend(base, blue, coil)
        z = blend(z, mint, band(y+1.6*sin(.45*U + t*2.1), .85))
        z = blend(z, white, oval(U-4*cos(t*1.5), V-6*sin(t*1.5), 1.45, 1.45))
        light = blend(light, z, gate(t,7,25,1.2))
    if 21 < t < 46:
        # Three lanes with light traveling upward, each on its own clock.
        z = base
        for i in range(3):
            dy = (V + 4.1*t + 7.5*i+13) % 27 - 13
            dx = U-6*(i-1)-.7*sin(t+i)
            z = blend(z, blue, .43*band(dx,.94))
            z += [white, mint, rgb(0x967FFF)][i] * (band(dx,1.25)*exp(-.04*dy*dy))[...,None]
        z = blend(z, white, smooth((37.5-t)*1.4 + .32*V)*smooth((t-32.7)*1.4-.36*U)*.92)
        z = blend(z, blue, band(U-6*sin(.25*V+.79*t),.85)*gate(t,31.6,39))
        light = blend(light,z,gate(t,21,46,1.4))
    if 41 < t < 75:
        # A globe of broken longitude arcs lifts clear of a rolling horizon.
        hy = V-4*cos(.38*t)
        u = U+4*sin(.51*t)
        rho = sqrt(u*u + hy*hy)
        sy = sqrt(np.maximum(.1, 106 - hy*hy))
        wrap = np.arcsin(sat((u/sy+1)*.5)*2-1)
        alt = cos(6*wrap - t*2.22) + cos(1.17*hy + 1.1*sin(t))
        z = blend(base, rgb(0x095994), .89*sat(10.2-rho))
        z = blend(z, mint, sat(10.5-rho)*smooth(alt-.41))
        z = blend(z, white, band(rho-10.25,.49)*sat(.52-.04*hy))
        wave = band(V-5*sin(U*.18+2*t),.65)+band(V+4*cos(U*.14+t*1.7),.7)
        z = blend(z,base+white*(.68*wave)[..., None],gate(t,50,70,1.8))
        light = blend(light,z,gate(t,41,75,1.6))
    if 70 < t < 107:
        f = phase*59
        # Reflected tiles chase one another around a folding chevron.
        ry = V*(.66+.23*sin(f)) + 2.1*cos(phase*14)
        rx = U*(1+.38*sin(f))
        z = blend(under, rgb(0x413A97), exp(-.018*(rx**2+ry**2)))
        for i in range(3):
            dy = ry - 3.2*(i-1)+.45*abs_(rx)-.6*sin(f+2*i)
            stroke = band(dy,.80)*sat(9-abs_(rx)+2*cos(f+rx*.49))
            z = blend(z, [rgb(0x778FFF), white, white][i],stroke)
        z = blend(z, white, oval(U+10*cos(f),V-6*sin(f),1,1))
        light = blend(light,z,gate(t,70,107,1.6))
    if 102 < t < 130:
        # Five blocks fill, settle and let a new pulse through.
        z = blend(rgb(0x020915), rgb(0x055558), exp(-.042*(r-2*cos(t))**2))
        for i in range(5):
            dx = U-(i-2)*4.26
            v = V - 2.3*cos(i*1.1-t*1.7)
            k = band(dx,1.59)*band(v,1.5+.9*cos(1.22*t+i))
            z = blend(z,mint + rgb(0x802222)*(.5+.5*sin(t*2+i)),k)
        z = blend(z,white,band(R-((t*4)%19),.7)*.21)
        light = blend(light,z,gate(t,102,130,2.2))
    return lit(light)


PIXELS = "46ba836336a42e10530dc2fa2e2463f6d62e5e7a42d4397933c220fd849ae8bd"
PACK = "a3f723814facee45b8fcec11a0184a688f5004e0bc74792c6109e0080749fee7"


def crc32c(data):
    lut = []
    for j in range(256):
        for _ in range(8):
            j = (j >> 1) ^ (0x82F63B78 if j & 1 else 0)
        lut.append(j)
    state = 0xffffffff
    for byte in data:
        state = (state >> 8) ^ lut[(state ^ byte) & 255]
    return state ^ 0xffffffff


def frames():
    pixels = b"".join(west(i / 25).tobytes() for i in range(3250))
    if hashlib.sha256(pixels).hexdigest() != PIXELS:
        raise ValueError("Unexpected RGB film, check the drawing before distribution")
    return pixels


def package(pixels):
    payload = struct.pack("<4sIII", b"RWM1", 1, 3250, 4800) + pixels
    raw = payload + struct.pack("<I", crc32c(payload))
    if hashlib.sha256(raw).hexdigest() != PACK:
        raise ValueError("Unexpected west wall payload")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for west.mov and rwwest.bin")
    target = parser.parse_args().output
    target.mkdir()
    pixels = frames()
    raw = package(pixels)
    movie = target / "west.mov"
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-filter_threads", "1", "-threads", "1"]
    subprocess.run(cmd + [
        "-f", "rawvideo", "-framerate", "25", "-video_size", "23x25", "-pix_fmt", "rgb24",
        "-i", "-", "-an", "-threads", "1", "-c:v", "png", "-pix_fmt", "rgb24",
        "-fflags", "+bitexact", "-flags:v", "+bitexact", "-n", str(movie)
    ], input=pixels, check=True)
    check = subprocess.check_output(cmd + [
        "-i", str(movie), "-c:v", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-f", "rawvideo", "-"
    ])
    if check != pixels:
        raise ValueError("Movie failed the lossless round trip")
    with (target / "rwwest.bin").open("xb") as out:
        out.write(raw)
    print("Verified 3,250 silent frames, 25 fps, 130 seconds")


if __name__ == "__main__":
    main()
