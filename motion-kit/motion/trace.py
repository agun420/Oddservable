"""Uniform Catmull–Rom geometry. Distances are measured on the sampled curve."""
import numpy as np
from PIL import ImageDraw
from .effects import light

class Path:
    def __init__(self, knots, samples=64):
        k = np.asarray(knots, dtype=float)
        if len(k) < 2:
            raise ValueError("A path needs two landmarks")
        padded = np.vstack([k[0], k, k[-1]])
        t = np.linspace(0, 1, samples, endpoint=False)[:, None]
        segments = []
        for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):
            segments.append(.5*(2*b + (-a+c)*t + (2*a-5*b+4*c-d)*t**2
                                + (-a+3*b-3*c+d)*t**3))
        points = np.vstack([*segments, k[-1]])
        distances = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
        if distances[-1] == 0:
            raise ValueError("Zero-length path")
        keep = np.r_[True, np.diff(distances)>0]
        self.vertices = points[keep]
        self.u = distances[keep]/distances[-1]
        self.line = list(map(tuple, self.vertices))

    def at(self, u):
        return tuple(np.interp(u, self.u, axis) for axis in self.vertices.T)

    def draw(self, image, u, color, scale, moving=True):
        head = self.at(u)
        end = self.u.searchsorted(u, side="right")
        points = self.line[:end] + [head]
        pen = ImageDraw.Draw(image)
        for width, intensity in [(12,.19),(7,.52),(3,1)]:
            pen.line(points, fill=tuple(round(c*intensity) for c in color),
                     width=max(1,round(width*scale)), joint="curve")
        if moving:
            light(image, head, 20*scale, color)
