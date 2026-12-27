"""Puts pictures into one large jpg. Needs only numpy and av, which the maker already has."""
import av, numpy as np


def small(frame, w, h): return frame.reformat(width=w, height=h, format="rgb24").to_ndarray()


def save(tiles, path, cols):
    h, w = tiles[0].shape[:2]; rows = -(-len(tiles) // cols)
    big = np.full((rows * h, cols * w, 3), 20, np.uint8)
    for i, t in enumerate(tiles): big[i // cols * h:i // cols * h + h - 2, i % cols * w:i % cols * w + w - 2] = t[:h - 2, :w - 2]
    c = av.CodecContext.create("mjpeg", "w"); c.width, c.height, c.pix_fmt = big.shape[1], big.shape[0], "yuvj420p"
    from fractions import Fraction
    c.time_base = Fraction(1, 25); c.options = {"qmin": "2", "qmax": "4"}
    f = av.VideoFrame.from_ndarray(big, format="rgb24").reformat(format="yuvj420p"); f.pts = 0
    with open(path, "wb") as o: o.write(b"".join(bytes(p) for p in [*c.encode(f), *c.encode(None)]))
