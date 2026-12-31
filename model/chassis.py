"""Sweep helpers shared with the authored SK 30 chassis."""


def _sweep(g, material, rings):
    """Join convex sections wound toward the end of the sweep."""
    g.face(material, rings[0][::-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            g.face(material, (a[i], a[j], b[j], b[i]))
    g.face(material, rings[-1])


def _strip(g, material, x, width, sections):
    rings = []
    left, right = x - width / 2, x + width / 2
    for z, low, high in sections:
        rings.append([(left, low, z), (right, low, z),
                      (right, high, z), (left, high, z)])
    _sweep(g, material, rings)
