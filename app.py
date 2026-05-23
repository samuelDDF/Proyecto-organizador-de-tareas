from flask import Flask, render_template, request, redirect
import json, os

app = Flask(__name__)

class NodoProyecto:
    def __init__(self, nombre, descripcion, importancia, vencimiento):
        self.nombre = nombre
        self.descripcion = descripcion
        self.importancia = int(importancia)
        self.vencimiento = vencimiento
        self.izq = None
        self.der = None

class ArbolProyectos:
    def __init__(self):
        self.raiz = NodoProyecto("Proyecto Base", "Nodo raíz fijo", 3, "2026-01-01")

    def insertar(self, raiz, nombre, descripcion, importancia, vencimiento):
        if raiz is None:
            return NodoProyecto(nombre, descripcion, importancia, vencimiento)

        if (vencimiento, -int(importancia)) < (raiz.vencimiento, -raiz.importancia):
            raiz.izq = self.insertar(raiz.izq, nombre, descripcion, importancia, vencimiento)
        else:
            raiz.der = self.insertar(raiz.der, nombre, descripcion, importancia, vencimiento)
        return raiz

    def agregar_proyecto(self, nombre, descripcion, importancia, vencimiento):
        self.raiz = self.insertar(self.raiz, nombre, descripcion, importancia, vencimiento)

    def inorden(self, raiz, lista):
        if raiz:
            self.inorden(raiz.izq, lista)
            lista.append(raiz)
            self.inorden(raiz.der, lista)

    def listar_proyectos(self):
        lista = []
        self.inorden(self.raiz, lista)
        return lista

# ================== Persistencia ==================
DB_FILE = "proyectos.json"

def guardar_proyectos(lista):
    data = [
        {"nombre": p.nombre, "descripcion": p.descripcion,
         "importancia": p.importancia, "vencimiento": p.vencimiento}
        for p in lista if p.nombre != "Proyecto Base"
    ]
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def cargar_proyectos(arbol):
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            for p in data:
                arbol.agregar_proyecto(p["nombre"], p["descripcion"], p["importancia"], p["vencimiento"])

# ================== Rutas Flask ==================
@app.route("/", methods=["GET", "POST"])
def index():
    arbol = ArbolProyectos()
    cargar_proyectos(arbol)

    if request.method == "POST":
        nombre = request.form["nombre"]
        descripcion = request.form["descripcion"]
        fecha = request.form["fecha"]
        importancia = request.form["nivel"]
        arbol.agregar_proyecto(nombre, descripcion, importancia, fecha)
        guardar_proyectos(arbol.listar_proyectos())
        return redirect("/")

    proyectos = arbol.listar_proyectos()
    return render_template("index.html", proyectos=proyectos, filtro="0", mensaje=None)

@app.route("/filtrar", methods=["POST"])
def filtrar():
    nivel = request.form["filtro"]
    arbol = ArbolProyectos()
    cargar_proyectos(arbol)
    proyectos = arbol.listar_proyectos()

    if nivel != "0":  # 0 = Todos
        proyectos = [p for p in proyectos if str(p.importancia) == nivel]

    return render_template("index.html", proyectos=proyectos, filtro=nivel, mensaje=f"Mostrando proyectos con importancia {nivel}")

@app.route("/buscar", methods=["POST"])
def buscar():
    nombre = request.form["buscar_nombre"].strip().lower()
    arbol = ArbolProyectos()
    cargar_proyectos(arbol)
    proyectos = arbol.listar_proyectos()

    resultado = [p for p in proyectos if nombre in p.nombre.lower()]
    return render_template("index.html", proyectos=resultado, filtro="buscar", mensaje=f"Resultado de búsqueda para: {nombre}")

@app.route("/eliminar", methods=["POST"])
def eliminar():
    nombre = request.form["eliminar_nombre"].strip().lower()
    arbol = ArbolProyectos()
    cargar_proyectos(arbol)
    proyectos = arbol.listar_proyectos()

    proyectos_filtrados = [p for p in proyectos if p.nombre.lower() != nombre]
    guardar_proyectos(proyectos_filtrados)

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
