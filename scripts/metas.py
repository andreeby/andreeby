"""Genera assets/goals.svg. Para cambiar tus metas, edita solo la lista METAS."""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

# (texto, ¿cumplida?)
METAS = [
    ("Pass my university thesis", True),
    ("Finish my first complete video game", False),
    ("Publish my web portfolio", True),
    ("Contribute to an open source project", False),
    ("Master the fundamentals of JavaScript and C#", False),
]

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = base64.b64encode((RAIZ / "scripts" / "fredoka.woff2").read_bytes()).decode()
DESTELLO = "M0 -10Q1.5 -1.5 10 0Q1.5 1.5 0 10Q-1.5 1.5 -10 0Q-1.5 -1.5 0 -10Z"


def fila(indice, texto, cumplida):
    y = 96 + indice * 70
    borde = "#22D3A7" if cumplida else "#A855F7"
    if cumplida:
        icono = (
            '<circle cx="58" cy="29" r="18" fill="#22D3A7"/>'
            '<path d="M49 29l6 7 13-14" fill="none" stroke="#0B1118" stroke-width="4.5" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
        )
        estado, color = "done!", "#22D3A7"
    else:
        icono = (
            '<circle cx="58" cy="29" r="17" fill="none" stroke="#A855F7" stroke-width="3" '
            'stroke-dasharray="6 6" stroke-linecap="round"/>'
            '<circle class="p" cx="58" cy="29" r="6" fill="#68E5FF"/>'
        )
        estado, color = "on my way", "#68E5FF"
    return (
        f'<g transform="translate(0 {y})">'
        f'<rect x="24" width="952" height="58" rx="29" fill="#111C27" stroke="{borde}" stroke-opacity=".55" stroke-width="2"/>'
        f"{icono}"
        f'<text x="94" y="37" font-size="22">{escape(texto)}</text>'
        f'<text x="948" y="36" font-size="18" text-anchor="end" style="fill:{color}">{estado}</text>'
        "</g>"
    )


def main():
    hechas = sum(1 for _, cumplida in METAS if cumplida)
    alto = 96 + len(METAS) * 70 + 12
    avance = 560 * hechas / max(1, len(METAS))
    filas = "".join(fila(i, texto, cumplida) for i, (texto, cumplida) in enumerate(METAS))
    destellos = "".join(
        f'<g transform="translate({x} {y})"><path class="p" d="{DESTELLO}" fill="#68E5FF" style="animation-delay:-{i}s"/></g>'
        for i, (x, y) in enumerate([(820, 34), (872, 62), (936, 40)])
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {alto}" role="img" aria-label="{hechas} of {len(METAS)} goals completed">
<style>@font-face{{font-family:F;src:url(data:font/woff2;base64,{FUENTE}) format('woff2')}}text{{font-family:F,sans-serif;fill:#F2F7F8}}
.p{{animation:p 2.6s ease-in-out infinite}}@keyframes p{{50%{{opacity:.2}}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="36" x2="596"><stop offset="0" stop-color="#35C7F4"/><stop offset="1" stop-color="#A855F7"/></linearGradient></defs>
<rect x="2" y="2" width="996" height="{alto - 4}" rx="36" fill="#0B1118" stroke="#35C7F4" stroke-opacity=".5" stroke-width="2"/>
<text x="36" y="44" font-size="24" style="fill:#68E5FF">{hechas} of {len(METAS)} goals unlocked</text>
<rect x="36" y="60" width="560" height="16" rx="8" fill="#111C27"/>
<rect x="36" y="60" width="{avance:.0f}" height="16" rx="8" fill="url(#g)"/>
{destellos}{filas}
</svg>
"""
    (RAIZ / "assets").mkdir(exist_ok=True)
    (RAIZ / "assets" / "goals.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
