from flask import Flask, render_template, abort
import os
from datetime import datetime

app = Flask(__name__)

# ─────────────────────────────────────────────
# CONFIGURACIÓN DE CONTENIDO
# ─────────────────────────────────────────────

# Carpeta donde están los archivos .txt de los capítulos literarios
CAPITULOS_DIR = "capitulos"

# Definición de los arcos y sus capítulos.
# Para agregar un nuevo capítulo: añade un dict con 'nombre_archivo' y 'nombre_mostrar'.
# Para agregar un nuevo arco: crea una nueva clave con su 'titulo' y lista de 'capitulos'.
arcos_literarios = {
    'tripulacion_pijama': {
        'titulo': 'Arco 1: Tripulación Pijama',
        'capitulos': [
            {'nombre_archivo': 'capitulo1.txt', 'nombre_mostrar': 'Capítulo 1: Navegando...'},
            {'nombre_archivo': 'capitulo2.txt', 'nombre_mostrar': 'Capítulo 2: El cuerpo de mi amigo...'},
            {'nombre_archivo': 'capitulo3.txt', 'nombre_mostrar': 'Capítulo 3: ¡El Capitán de la Marian, Logan!'},
            {'nombre_archivo': 'capitulo4.txt', 'nombre_mostrar': 'Capítulo 4: La batalla contra Logan'},
            {'nombre_archivo': 'capitulo5.txt', 'nombre_mostrar': 'Capítulo 5: El Reino Orange'},
            {'nombre_archivo': 'capitulo6.txt', 'nombre_mostrar': 'Capítulo 6: Las sombras del Reino Orange'},
        ]
    },
    'primer_mar': {
        'titulo': 'Arco 2: Primer Mar',
        'capitulos': [
            {'nombre_archivo': 'capitulo7.txt',  'nombre_mostrar': 'Capítulo 7: ¿¡Nuevos Rostros?!'},
            {'nombre_archivo': 'capitulo8.txt',  'nombre_mostrar': 'Capítulo 8: Arlong Park'},
            {'nombre_archivo': 'capitulo9.txt',  'nombre_mostrar': 'Capítulo 9: Próximamente'},
        ]
    }
}

# Registro de capítulos del manga ilustrado.
# Clave: número de capítulo | Valor: cantidad de páginas (paneles)
# Agrega aquí los nuevos capítulos cuando los suban.
capitulos_manga = {
    1: 14,
    # 2: 20,  ← ejemplo para cuando tengas el capítulo 2
}

# ─────────────────────────────────────────────
# UTILIDADES INTERNAS
# ─────────────────────────────────────────────

# Lista plana de todos los capítulos literarios para poder navegar entre ellos
_todos_los_capitulos = [cap for arco in arcos_literarios.values() for cap in arco['capitulos']]

def obtener_anterior_siguiente(nombre_archivo_actual):
    """Dado el nombre de archivo de un capítulo, devuelve el anterior y el siguiente."""
    try:
        index = next(i for i, c in enumerate(_todos_los_capitulos) if c['nombre_archivo'] == nombre_archivo_actual)
        anterior = _todos_los_capitulos[index - 1]['nombre_archivo'] if index > 0 else None
        siguiente = _todos_los_capitulos[index + 1]['nombre_archivo'] if index < len(_todos_los_capitulos) - 1 else None
        return anterior, siguiente
    except StopIteration:
        return None, None

# Inyectar el año actual en todas las plantillas automáticamente (para el footer)
@app.context_processor
def inyectar_año():
    return {'año_actual': datetime.now().year}

# ─────────────────────────────────────────────
# RUTAS
# ─────────────────────────────────────────────

@app.route("/")
def portada():
    return render_template("cover.html")


@app.route("/literario")
def literario():
    return render_template("literario.html", arcos=arcos_literarios)


@app.route("/literario/arco/<nombre_arco>")
def mostrar_arco(nombre_arco):
    arco = arcos_literarios.get(nombre_arco)
    if not arco:
        abort(404)
    return render_template("capitulos_por_arco.html", arco=arco, nombre_arco=nombre_arco)


@app.route("/capitulo/<nombre>")
def mostrar_capitulo(nombre):
    ruta = os.path.join(CAPITULOS_DIR, nombre)
    if not os.path.exists(ruta):
        abort(404)

    with open(ruta, "r", encoding="utf-8") as f:
        contenido = f.read()

    titulo = next((c['nombre_mostrar'] for c in _todos_los_capitulos if c['nombre_archivo'] == nombre), "Capítulo")
    anterior, siguiente = obtener_anterior_siguiente(nombre)

    return render_template(
        "capitulo_literario.html",
        titulo=titulo,
        contenido=contenido,
        anterior=anterior,
        siguiente=siguiente
    )


@app.route("/manga/<int:capitulo_id>")
def manga(capitulo_id):
    num_paneles = capitulos_manga.get(capitulo_id, 0)
    if num_paneles == 0:
        return render_template("proximamente.html", capitulo_id=capitulo_id)
    paneles = [f"P{i}.png" for i in range(1, num_paneles + 1)]
    return render_template("manga.html", capitulo_id=capitulo_id, paneles=paneles)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)
