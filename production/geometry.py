"""Parametric tissue surfaces, in local anatomical coordinates."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
import optics as gl
from optics import rot

V = np.array
ink = "493578"
navy = "32325f"
purple = "9264b3"
pink = "e990aa"
coral = "e26768"
teal = "4cb6ac"
cyan = "86ddca"
gold = "ffb728"
bone = "f4c8ac"


def rgb(c):
    return V(list(bytes.fromhex(c))) / 255 if isinstance(c, str) else V(c)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)


def power(x, e):
    return np.sign(x) * abs(x) ** e


def grid(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


class Shape:
    def __init__(self):
        self.v = []
        self.f = []
        self.n = 0

    def surface(self, p, c):
        n, m = p.shape[:2]
        d = np.roll(p, -1, 1) - np.roll(p, 1, 1)
        norm = unit(np.cross(d, np.gradient(p, axis=0)))
        norm[0] = norm[1]
        norm[-1] = norm[-2]
        i = np.arange(n * m).reshape(n, m)[:-1]
        j = np.roll(i, -1, axis=1)
        self.f.append(
            (np.stack([i, j, i + m, j, j + m, i + m], axis=-1) + self.n).ravel()
        )
        self.v.append(
            np.concatenate([p, norm, np.broadcast_to(rgb(c), p.shape)], axis=2).reshape(
                -1, 9
            )
        )
        self.n += m * n

    def oval(self, pos, r, c, e=1, R=None, n=24, disc=False):
        a = np.linspace(-pi / 2 + 0.0001, pi / 2 - 0.0001, n // 2 + 1)[:, None]
        b = np.arange(n) * 2 * pi / n
        u = power(np.cos(a), e)
        v = power(np.sin(a), e)
        if disc:
            v *= 0.36 + 1.75 * u * u
        p = grid(u * power(np.cos(b), e), v, u * power(np.sin(b), e)) * V(r)
        if R is not None:
            p = p @ R.T
        self.surface(p + pos, c)

    def tube(self, path, r, c, n=10):
        path = V(path)
        tangent = unit(np.gradient(path, axis=0))
        up = np.eye(3)[np.argmin(np.max(abs(tangent), axis=0))]
        right = unit(np.cross(tangent, up))
        top = np.cross(tangent, right)
        a = np.arange(n) * 2 * pi / n
        frame = (
            right[:, None, :] * np.cos(a)[None, :, None]
            + top[:, None, :] * np.sin(a)[None, :, None]
        )
        self.surface(
            path[:, None, :] + np.broadcast_to(r, (len(path),))[:, None, None] * frame,
            c,
        )

    def build(self):
        return gl.Object(np.vstack(self.v), np.concatenate(self.f))


def nuc(g, p, r, R=None):
    g.oval(p, r, ink, R=R, n=20)
    g.oval(V(p) + V(r) * [0.15, 0.18, 0.85], min(r) * 0.34, "ac80c6", n=12)



