#!/usr/bin/env python3
"""Gera as imagens de compartilhamento (1200x630) de cada post em assets/og/<slug>.jpg.

Rode no computador depois de adicionar um post:  python3 ferramentas/capas_og.py
Precisa do Pillow (pip install pillow) e da fonte Inter. Só cria as capas que ainda não existem;
use --todas para refazer todas. O build.py usa a capa se ela existir; se não, usa assets/og/site.jpg.
"""
import json, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / "assets" / "og"
W, H = 1200, 630
PAPEL = (248, 247, 245); GRADE = (236, 234, 230); TINTA = (28, 27, 26); TEXTO2 = (95, 93, 90)
FRAMB = (209, 42, 71); BRUMA = (251, 231, 236); BRANCO = (255, 255, 255)
FONTES = ["/usr/share/fonts/opentype/inter/", "/Library/Fonts/", "C:/Windows/Fonts/", str(Path.home() / ".fonts") + "/"]


def fonte(nome, tam):
    for pasta in FONTES:
        p = Path(pasta) / nome
        if p.exists():
            return ImageFont.truetype(str(p), tam)
    raise SystemExit(f"Fonte {nome} não encontrada. Instale a fonte Inter.")


def quebra(d, texto, f, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if d.textlength(teste, font=f) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    linhas.append(atual)
    return linhas


def capa(titulo, etiqueta, destino):
    img = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 50):
        d.line([(x, 0), (x, H)], fill=GRADE, width=1)
    for y in range(0, H, 50):
        d.line([(0, y), (W, y)], fill=GRADE, width=1)
    for cx, cy, c in [(21, 1, BRUMA), (22, 1, FRAMB), (22, 2, BRUMA), (0, 11, BRUMA), (1, 11, FRAMB)]:
        d.rectangle([cx * 50 + 1, cy * 50 + 1, (cx + 1) * 50 - 1, (cy + 1) * 50 - 1], fill=c)
    X = 72
    d.ellipse([X, 70, X + 18, 88], fill=FRAMB)
    d.text((X + 30, 79), "Lais Raniele", font=fonte("Inter-SemiBold.otf", 30), fill=TEXTO2, anchor="lm")
    fe = fonte("Inter-Bold.otf", 24)
    tw = d.textlength(etiqueta.upper(), font=fe)
    d.rounded_rectangle([X, 128, X + tw + 44, 176], radius=24, fill=TINTA)
    d.text((X + 22, 152), etiqueta.upper(), font=fe, fill=BRANCO, anchor="lm")
    tam = 76
    while tam > 44:
        f = fonte("InterDisplay-Black.otf", tam)
        linhas = quebra(d, titulo, f, W - 2 * X - 40)
        if len(linhas) <= 4 and len(linhas) * tam * 1.12 <= 330:
            break
        tam -= 2
    y = 215
    for l in linhas:
        d.text((X, y), l, font=f, fill=TINTA)
        y += int(tam * 1.12)
    d.rectangle([0, H - 14, W, H], fill=FRAMB)
    d.text((W - X, H - 52), "laisraniele.com.br", font=fonte("Inter-SemiBold.otf", 26), fill=TEXTO2, anchor="rm")
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, quality=84, optimize=True, progressive=True)


def main():
    todas = "--todas" in sys.argv
    posts = json.loads((RAIZ / "posts.json").read_text(encoding="utf-8"))
    feitas = 0
    site = OUT / "site.jpg"
    if todas or not site.exists():
        capa("Tutoriais de Google Planilhas, Gemini e IA, do jeito fácil", "Blog de tecnologia", site)
        feitas += 1
    for p in posts:
        destino = OUT / f"{p['slug']}.jpg"
        if destino.exists() and not todas:
            continue
        capa(p.get("tituloSeo") or p["titulo"], p["cat"], destino)
        feitas += 1
    print(f"{feitas} capa(s) gerada(s) em {OUT}")


if __name__ == "__main__":
    main()
