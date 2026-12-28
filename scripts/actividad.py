"""Genera un SVG accesible para el perfil a partir del calendario público de GitHub."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from html import escape
from itertools import groupby
import json
import os
from pathlib import Path
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree

LOGIN = "yankardev"
DIA = timedelta(days=1)
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
QUERY = """
query Perfil($cuenta: String!, $cursor: String) {
  user(login: $cuenta) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, after: $cursor, isFork: false,
                 privacy: PUBLIC, ownerAffiliations: [OWNER]) {
      nodes { name primaryLanguage { name } }
      pageInfo { endCursor hasNextPage }
    }
  }
}
"""


def consultar():
    """Solo consulta fechas, cantidades y lenguajes de repositorios públicos propios."""
    cursor, lenguajes, dias = None, {}, {}
    while True:
        payload = json.dumps({"query": QUERY, "variables": {"cuenta": LOGIN, "cursor": cursor}})
        req = Request("https://api.github.com/graphql", data=payload.encode(), headers={
            "Authorization": "Bearer " + os.environ["GH_TOKEN"],
            "Content-Type": "application/json",
            "User-Agent": "perfil-yankardev",
        })
        for intento in range(3):
            try:
                with urlopen(req, timeout=30) as respuesta:
                    datos = json.load(respuesta)
                break
            except OSError:
                if intento == 2:
                    raise
                time.sleep(3 * (intento + 1))
        if datos.get("errors"):
            raise RuntimeError(datos["errors"][0]["message"])
        cuenta = datos["data"]["user"]
        if cursor is None:
            calendario = cuenta["contributionsCollection"]["contributionCalendar"]
            for semana in calendario["weeks"]:
                for dia in semana["contributionDays"]:
                    dias[date.fromisoformat(dia["date"])] = dia["contributionCount"]
        repos = cuenta["repositories"]
        for repo in repos["nodes"]:
            if repo["name"] != LOGIN and repo["primaryLanguage"]:
                lenguajes[repo["name"]] = repo["primaryLanguage"]["name"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]
    if len(dias) < 365 or not lenguajes:
        raise ValueError("Datos de GitHub incompletos. Se conserva el gráfico anterior.")
    return dias, lenguajes


def recuento(valores):
    """Una racha sigue vigente hasta el fin del primer día sin actividad."""
    activos = [v > 0 for v in valores]
    mejor = max((sum(g) for positivo, g in groupby(activos) if positivo), default=0)
    actual = 0
    for activo in reversed(activos if activos[-1] else activos[:-1]):
        if not activo:
            break
        actual += 1
    return sum(valores), sum(activos), actual, mejor


def recorrido(activos, columnas):
    """Cruza el calendario de izquierda a derecha sin saltarse las celdas activas."""
    objetivos = defaultdict(list)
    for col, fila in activos:
        objetivos[col].append(fila)
    fila = 3
    pasos = [(-1, fila)]
    for col in range(columnas):
        pasos.append((col, fila))
        filas = sorted(objetivos[col])
        if not filas:
            continue
        # Entra por el extremo más cercano y recorre la semana completa.
        if abs(fila - filas[0]) > abs(fila - filas[-1]):
            filas.reverse()
        for fin in (filas[0], filas[-1]):
            while fila != fin:
                fila += 1 if fin > fila else -1
                pasos.append((col, fila))
    pasos.append((columnas, fila))
    return pasos


def serpiente(pasos):
    duracion = max(16, round(len(pasos) * .14, 1))
    ruta = " ".join(f"{i * 100 / (len(pasos)-1):.3f}%"
                    f"{{transform:translate({73 + col*17}px,{172 + fila*17}px)}}"
                    for i, (col, fila) in enumerate(pasos))
    css = f"""<style>
      .snake {{ opacity:0 }}
      @media (prefers-reduced-motion:no-preference) {{
        .snake {{ animation:mover {duracion}s linear infinite, mostrar {duracion}s linear infinite }}
        @keyframes mover {{ {ruta} }}
        @keyframes mostrar {{ 0%,100%{{opacity:0}} 1.5%,97%{{opacity:1}} }}
      }}
    </style>"""
    piezas = []
    for i in range(9, -1, -1):
        lado = 16 - i * .95
        relleno = ("#bcffcb", "#86ff92", "#65f99a", "#45f790", "#32df84",
                   "#21c674", "#1fa962", "#198a57", "#16794f", "#146242")[i]
        ojos = ('<circle cx="3.5" cy="-3" r="1.6" fill="#002416"/>'
                '<circle cx="3.5" cy="3" r="1.6" fill="#002416"/>') if i == 0 else ''
        piezas.append(f'<g class="snake" style="animation-delay:{i*duracion/(len(pasos)-1)*.85:.3f}s">'
                      f'<rect x="{-lado/2:.2f}" y="{-lado/2:.2f}" width="{lado:.2f}" height="{lado:.2f}" '
                      f'rx="5" fill="{relleno}" stroke="#061811" stroke-width="1.2"/>{ojos}</g>')
    return css + "\n".join(piezas)


def dibujar(dias, lenguajes):
    fin = max(dias)
    inicio = fin - 364 * DIA
    domingo = inicio - ((inicio.weekday()+1) % 7) * DIA
    fechas = [inicio + i * DIA for i in range(365)]
    valores = [dias[d] for d in fechas]
    if any(type(n) is not int or n < 0 for n in valores):
        raise ValueError("Recuento de contribuciones inválido")
    metricas = recuento(valores)
    cantidades = Counter(v for v in lenguajes.values() if v)
    ranking = sorted(cantidades.items(), key=lambda x: (-x[1], x[0]))
    if len(ranking) > 6:
        ranking = ranking[:5] + [("Otros", sum(n for _, n in ranking[5:]))]
    total_repos = sum(cantidades.values())
    if not total_repos:
        raise ValueError("No hay repositorios con un lenguaje principal")
    alt = (f"{metricas[0]} contribuciones en {metricas[1]} días. Racha actual de {metricas[2]} días, "
           f"mejor racha de {metricas[3]} días. Repositorios por lenguaje principal: "
           + ", ".join(f"{k} ({n})" for k, n in ranking))
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="480" viewBox="0 0 1000 480" '
        'role="img" aria-labelledby="titulo descripcion" font-family="Segoe UI, Arial, Liberation Sans, sans-serif">',
        '<title id="titulo">Mi actividad pública en GitHub</title>',
        f'<desc id="descripcion">{escape(alt)}</desc>',
        '<defs><linearGradient id="bg" x2=".85" y2=".7"><stop stop-color="#06170f"/>'
        '<stop offset="1" stop-color="#0c251d"/></linearGradient></defs>',
        '<rect x="1" y="1" width="998" height="478" rx="17" fill="url(#bg)" stroke="#285441" stroke-width="2"/>',
    ]
    add = partes.append

    def texto(x, y, valor, size=19, color="#c2dacf", weight=400, anchor="start"):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(str(valor))}</text>')

    texto(34, 36, "Últimos 365 días", 22, "#eefff7", 600)
    desde = f"{inicio.day} {MESES[inicio.month-1]} {inicio.year}"
    hasta = f"{fin.day} {MESES[fin.month-1]} {fin.year}"
    texto(966, 36, f"{desde} – {hasta} (UTC)", 18, anchor="end")
    add('<path d="M34 51H966 M34 309H966" stroke="#315346"/>')
    etiquetas = ("Contribuciones", "Días activos", "Racha actual", "Mejor racha")
    for i, (valor, titulo) in enumerate(zip(metricas, etiquetas)):
        x = 34 + i * 241
        cifra = f"{valor:,}".replace(",", " ") if i < 2 else f"{valor} día" + ("s" if valor != 1 else "")
        texto(x, 93, cifra, 39, "#64f7af" if i == 0 else "#f5fff9", 700)
        texto(x, 120, titulo, 20)
        if i:
            add(f'<path d="M{x-27} 67v51" stroke="#30503e"/>')

    aristas = []
    cols = (fin - domingo).days // 7 + 1
    tonos = ["#1b392f", "#166448", "#1a9862", "#34cb84", "#69f7ac"]
    for fila, letra in ((1, "Lu"), (3, "Mi"), (5, "Vi")):
        texto(27, 178 + fila*17, letra, 16)
    for dia, n in zip(fechas, valores):
        col, fila = divmod((dia - domingo).days, 7)
        if dia.day == 1 and col < cols - 2:
            texto(66 + 17*col, 151, MESES[dia.month-1], 17)
        nivel = sum(n >= corte for corte in (1, 4, 10, 50))
        if n:
            aristas.append((col, fila))
        add(f'<rect x="{66+col*17}" y="{165+fila*17}" width="14" height="14" rx="3" fill="{tonos[nivel]}"/>')
    if aristas:
        add(serpiente(recorrido(aristas, cols)))

    texto(34, 344, "Lenguaje principal por repositorio", 22, "#eefff7", 600)
    texto(966, 344, f"{total_repos} repositorios con lenguaje detectado", 18, anchor="end")
    colores = ("#50eca4", "#64c8ff", "#ffd572", "#c4a5fa", "#fa917b", "#a2b9c8")
    acumulado = 0
    for i, (lang, n) in enumerate(ranking):
        inicio_x = round(932*acumulado/total_repos)
        acumulado += n
        ancho = round(932*acumulado/total_repos) - inicio_x - 2
        if ancho > 0:
            add(f'<rect x="{34+inicio_x}" y="361" width="{ancho}" height="13" rx="3" fill="{colores[i]}"/>')
        x, y = 34 + 322*(i%3), 407 + 40*(i//3)
        add(f'<circle cx="{x+7}" cy="{y-6}" r="6" fill="{colores[i]}"/>')
        texto(x+25, y, lang if len(lang) < 20 else lang[:17]+'…', 20, "#e2f4ed")
        texto(x+282, y, n, 21, colores[i], 700, "end")
    add('</svg>')
    svg = '\n'.join(partes) + '\n'
    ElementTree.fromstring(svg)
    return svg


if __name__ == "__main__":
    Path("actividad.svg").write_text(dibujar(*consultar()), encoding="utf-8")
