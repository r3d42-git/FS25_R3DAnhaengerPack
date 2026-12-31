"""Rounded perimeter and ring helpers shared with the authored cab."""
from math import cos, pi, sin


def rounded(u, v, w, h, r, steps=6):
    """CCW perimeter in a panel's local plane."""
    r = min(r, w*.49, h*.49)
    for k,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(steps+1):
            t = (k+j/steps)*pi/2
            yield u+a*(w*.5-r)+r*cos(t), v+b*(h*.5-r)+r*sin(t)


def band(g, mat, a, b, closed=True):
    for i in range(0 if closed else 1,len(a)):
        g.face(mat, (a[i-1],a[i],b[i],b[i-1]))


def solid(g, mat, rings):
    g.face(mat, rings[0][::-1])
    for a,b in zip(rings,rings[1:]):
        band(g,mat,a,b)
    g.face(mat,rings[-1])
