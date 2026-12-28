"""Genera assets/stats.svg y assets/languages.svg con los datos públicos de GitHub."""
import base64
import json
import os
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USUARIO = os.environ.get("USUARIO", "andreeby")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
RAIZ = Path(__file__).resolve().parent.parent
FUENTE = base64.b64encode((RAIZ / "scripts" / "fredoka.woff2").read_bytes()).decode()
COLORES = ["#35C7F4", "#A855F7", "#22D3A7", "#68E5FF", "#72C8C7", "#F0E2BF"]


def api(ruta):
    cabeceras = {"Accept": "application/vnd.github+json", "User-Agent": USUARIO}
    if TOKEN:
        cabeceras["Authorization"] = f"Bearer {TOKEN}"
    peticion = urllib.request.Request("https://api.github.com" + ruta, headers=cabeceras)
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return json.load(respuesta)


def repositorios():
    lista, pagina = [], 1
    while True:
        lote = api(f"/users/{USUARIO}/repos?per_page=100&page={pagina}")
        lista += lote
        if len(lote) < 100:
            return lista
        pagina += 1


def tarjeta(titulo, cuerpo):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="240" viewBox="0 0 480 240" role="img" aria-label="{titulo}">
<style>@font-face{{font-family:F;src:url(data:font/woff2;base64,{FUENTE}) format('woff2')}}text{{font-family:F,sans-serif;fill:#F2F7F8}}</style>
<rect x="2" y="2" width="476" height="236" rx="34" fill="#0B1118" stroke="#35C7F4" stroke-opacity=".6" stroke-width="2"/>
<text x="30" y="46" font-size="23" style="fill:#68E5FF">{titulo}</text>
{cuerpo}
</svg>
"""


def tarjeta_stats(datos):
    cuerpo = ""
    for i, (nombre, valor) in enumerate(datos):
        x = 30 + (i % 3) * 144
        y = 68 + (i // 3) * 80
        color = COLORES[i % len(COLORES)]
        cuerpo += (
            f'<rect x="{x}" y="{y}" width="132" height="70" rx="22" fill="#111C27"/>'
            f'<text x="{x + 66}" y="{y + 36}" font-size="28" text-anchor="middle" style="fill:{color}">{valor}</text>'
            f'<text x="{x + 66}" y="{y + 58}" font-size="14" text-anchor="middle">{nombre}</text>'
        )
    return tarjeta("my github stats", cuerpo)


def tarjeta_lenguajes(totales):
    total = sum(totales.values())
    mejores = sorted(totales.items(), key=lambda par: par[1], reverse=True)[:5]
    cuerpo = ""
    for i, (nombre, bytes_) in enumerate(mejores):
        y = 72 + i * 32
        parte = bytes_ / total
        cuerpo += (
            f'<text x="30" y="{y + 12}" font-size="15">{escape(nombre)}</text>'
            f'<rect x="150" y="{y}" width="236" height="14" rx="7" fill="#111C27"/>'
            f'<rect x="150" y="{y}" width="{max(14, 236 * parte):.1f}" height="14" rx="7" fill="{COLORES[i]}"/>'
            f'<text x="450" y="{y + 12}" font-size="14" text-anchor="end">{parte:.1%}</text>'
        )
    if not mejores:
        cuerpo = '<text x="30" y="130" font-size="16">no public code yet</text>'
    return tarjeta("top languages", cuerpo)


def main():
    perfil = api(f"/users/{USUARIO}")
    repos = [r for r in repositorios() if not r["fork"]]
    lenguajes = {}
    for repo in repos:
        for nombre, cantidad in api(f"/repos/{repo['full_name']}/languages").items():
            lenguajes[nombre] = lenguajes.get(nombre, 0) + cantidad

    datos = [
        ("commits", api(f"/search/commits?q=author:{USUARIO}&per_page=1")["total_count"]),
        ("pull requests", api(f"/search/issues?q=author:{USUARIO}+type:pr&per_page=1")["total_count"]),
        ("issues", api(f"/search/issues?q=author:{USUARIO}+type:issue&per_page=1")["total_count"]),
        ("repositories", perfil["public_repos"]),
        ("stars", sum(r["stargazers_count"] for r in repos)),
        ("followers", perfil["followers"]),
    ]

    (RAIZ / "assets").mkdir(exist_ok=True)
    (RAIZ / "assets" / "stats.svg").write_text(tarjeta_stats(datos), encoding="utf-8")
    (RAIZ / "assets" / "languages.svg").write_text(tarjeta_lenguajes(lenguajes), encoding="utf-8")


if __name__ == "__main__":
    main()
