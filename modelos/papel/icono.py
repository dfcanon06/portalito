# El icono de la pestaña: la estrella de fieltro del portal (sin la cola), recortada con su reborde blanco,
# sobre un cuadrado de cielo de papel. Genera icono-32.png, icono-180.png (iPhone) e icono-512.png en la raíz,
# y marca/perfil-800.png, la foto de perfil para las cuentas del proyecto.
#   python modelos/papel/icono.py
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import portal
from portal import P, estrella_pts, pespunte, mezcla
from capas import suave

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')

def estrella_sola():
    W = H = 300
    D = P(W, H, px=4, semilla=74).D   # dibujada en grande, para que la foto de perfil salga nítida
    ORO_O, ORO, ORO_C, CREMA = '#d9a033', '#f0c04a', '#f8da84', '#fff2c8'
    cx, cy, giro = 150, 156, -0.1
    punta = lambda rs, ri, n=9: suave(estrella_pts(cx, cy, rs, ri, giro), n)
    D.pieza(D.poli(punta([134] * 5, 74)), ORO_O, alto=0.9)
    cuerpo = punta([120] * 5, 64)
    D.pieza(D.poli(cuerpo), ORO, alto=0.75)
    pespunte(D, punta([100] * 5, 52), mezcla(ORO, '#8a5a1a', 0.42), 2.3, 13, 0.45)
    D.pieza(D.poli(punta([58] * 5, 32)), ORO_C, alto=0.5)
    D.pieza(D.elip(cx, cy, 15, 15), CREMA, alto=0.4)
    return D.imagen(12, final=640, recorta=True, pad=16)

def fondo(n, redondo=True):
    """cuadrado (de esquinas redondas, o entero para las fotos de perfil) con el azul del cielo de papel y dos ondas de fieltro"""
    k = 4; N = n * k
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    capa = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rectangle((0, 0, N, N), fill='#86add6')
    for i, col in ((1, '#9cbde0'), (2, '#b5cfe8')):
        y0 = int(N * (0.0 + i * 0.3))
        pts = [(0, y0 + int(N * 0.05))] + [(x, y0 + int(N * 0.05 + np.sin(x / N * 6.2 + i) * N * 0.03)) for x in range(0, N + 1, N // 40)] + [(N, N), (0, N)]
        d.polygon(pts, fill=col)
    mascara = Image.new('L', (N, N), 0); ImageDraw.Draw(mascara).rounded_rectangle((0, 0, N - 1, N - 1), radius=int(N * 0.22) if redondo else 0, fill=255)
    im.paste(capa, (0, 0), mascara)
    return im.resize((n, n), Image.LANCZOS)

if __name__ == '__main__':
    est = estrella_sola()
    for n in (32, 180, 512):
        f = fondo(n)
        lado = int(n * (0.9 if n <= 32 else 0.8))
        e = est.copy(); e.thumbnail((lado, lado), Image.LANCZOS)
        if n > 32:   # una sombra suave debajo, como el resto de recortables
            sombra = Image.new('RGBA', e.size, (40, 50, 80, 0)); sombra.putalpha(e.getchannel('A').point(lambda a: a * 0.35))
            sombra = sombra.filter(ImageFilter.GaussianBlur(n * 0.012))
            f.alpha_composite(sombra, ((n - e.width) // 2 + int(n * 0.01), (n - e.height) // 2 + int(n * 0.02)))
        f.alpha_composite(e, ((n - e.width) // 2, (n - e.height) // 2))
        f.save(os.path.join(RAIZ, f'icono-{n}.png'), optimize=True)
        print(f'icono-{n}.png', f.size)
    # foto de perfil (Google, GitHub, Buy Me a Coffee...): cuadrada entera y con la estrella más pequeña,
    # para que quepa aunque la recorten en círculo
    n = 800; f = fondo(n, redondo=False); e = est.copy(); e.thumbnail((int(n * 0.74), int(n * 0.74)), Image.LANCZOS)
    sombra = Image.new('RGBA', e.size, (40, 50, 80, 0)); sombra.putalpha(e.getchannel('A').point(lambda a: a * 0.35))
    f.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)), ((n - e.width) // 2 + 8, (n - e.height) // 2 + 16))
    f.alpha_composite(e, ((n - e.width) // 2, (n - e.height) // 2))
    os.makedirs(os.path.join(RAIZ, 'marca'), exist_ok=True)
    f.convert('RGB').save(os.path.join(RAIZ, 'marca', 'perfil-800.png'), optimize=True)
    print('marca/perfil-800.png', f.size)
