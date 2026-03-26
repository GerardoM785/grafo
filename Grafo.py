import tkinter as tk
from tkinter import messagebox
import math

class Grafo:
    def __init__(self, dirigido=False):
        self.dirigido = dirigido
        self.vertices = {}
        self.aristas = []

    def insertar_vertice(self, v):
        if v in self.vertices:
            return False
        self.vertices[v] = []
        return True

    def insertar_arista(self, v, w):
        if v not in self.vertices or w not in self.vertices:
            return False
        self.aristas.append((v, w))
        self.vertices[v].append(w)
        if not self.dirigido:
            self.vertices[w].append(v)
        return True

    def eliminar_vertice(self, v):
        if v not in self.vertices:
            return False
        del self.vertices[v]
        self.aristas = [(a, b) for a, b in self.aristas if a != v and b != v]
        for key in self.vertices:
            if v in self.vertices[key]:
                self.vertices[key].remove(v)
        return True

    def eliminar_arista(self, v, w):
        if (v, w) in self.aristas:
            self.aristas.remove((v, w))
            self.vertices[v].remove(w)
            if not self.dirigido:
                self.vertices[w].remove(v)
            return True
        return False

    def grado(self, v):
        return len(self.vertices.get(v, []))

    def adyacentes(self, v):
        return self.vertices.get(v, [])


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Grafo con Interfaz")

        self.grafo = Grafo()
        self.radio = 20

        self.canvas = tk.Canvas(root, width=600, height=400, bg="white")
        self.canvas.pack()

        frame = tk.Frame(root)
        frame.pack()

        tk.Label(frame, text="Vértice:").grid(row=0, column=0)
        self.entry_v = tk.Entry(frame)
        self.entry_v.grid(row=0, column=1)

        tk.Label(frame, text="Destino:").grid(row=1, column=0)
        self.entry_w = tk.Entry(frame)
        self.entry_w.grid(row=1, column=1)

        tk.Button(frame, text="Agregar Vértice", command=self.agregar_vertice).grid(row=0, column=2)
        tk.Button(frame, text="Agregar Arista", command=self.agregar_arista).grid(row=1, column=2)
        tk.Button(frame, text="Eliminar Vértice", command=self.eliminar_vertice).grid(row=0, column=3)
        tk.Button(frame, text="Eliminar Arista", command=self.eliminar_arista).grid(row=1, column=3)

        tk.Button(frame, text="Grado", command=self.mostrar_grado).grid(row=2, column=0)
        tk.Button(frame, text="Adyacentes", command=self.mostrar_adyacentes).grid(row=2, column=1)

        self.dirigido_var = tk.BooleanVar()
        tk.Checkbutton(frame, text="Dirigido", variable=self.dirigido_var, command=self.cambiar_tipo).grid(row=2, column=2)

        self.posiciones = {}
        self.vertice_arrastrando = None

        # Eventos de mouse
        self.canvas.bind("<Button-1>", self.click_mouse)
        self.canvas.bind("<B1-Motion>", self.arrastrar)
        self.canvas.bind("<ButtonRelease-1>", self.soltar)

    def cambiar_tipo(self):
        self.grafo.dirigido = self.dirigido_var.get()
        self.dibujar()

    def agregar_vertice(self):
        v = self.entry_v.get()
        if self.grafo.insertar_vertice(v):
            self.posiciones[v] = self.generar_posicion()
            self.dibujar()
        else:
            messagebox.showerror("Error", "Vértice ya existe")

    def agregar_arista(self):
        v = self.entry_v.get()
        w = self.entry_w.get()
        if self.grafo.insertar_arista(v, w):
            self.dibujar()
        else:
            messagebox.showerror("Error", "Error al insertar arista")

    def eliminar_vertice(self):
        v = self.entry_v.get()
        if self.grafo.eliminar_vertice(v):
            if v in self.posiciones:
                del self.posiciones[v]
            self.dibujar()
        else:
            messagebox.showerror("Error", "No existe el vértice")

    def eliminar_arista(self):
        v = self.entry_v.get()
        w = self.entry_w.get()
        if self.grafo.eliminar_arista(v, w):
            self.dibujar()
        else:
            messagebox.showerror("Error", "No existe la arista")

    def mostrar_grado(self):
        v = self.entry_v.get()
        grado = self.grafo.grado(v)
        messagebox.showinfo("Grado", f"Grado de {v}: {grado}")

    def mostrar_adyacentes(self):
        v = self.entry_v.get()
        ady = self.grafo.adyacentes(v)
        messagebox.showinfo("Adyacentes", f"Adyacentes de {v}: {ady}")

    def generar_posicion(self):
        return (50 + len(self.posiciones)*80, 200)

    def dibujar(self):
        self.canvas.delete("all")

        # Aristas
        for v, w in self.grafo.aristas:
            if v in self.posiciones and w in self.posiciones:
                x1, y1 = self.posiciones[v]

        # 🔁 CICLO (v -> v)
                if v == w:
                    r = self.radio
                    self.canvas.create_oval(
                        x1 - r, y1 - 2*r,
                        x1 + r, y1,
                        outline="black"
                    )
                    if self.grafo.dirigido:
                        self.canvas.create_text(x1, y1 - 2*r, text="↺")
                else:
                    x2, y2 = self.posiciones[w]
                    self.canvas.create_line(x1, y1, x2, y2)

                    if self.grafo.dirigido:
                        self.dibujar_flecha(x1, y1, x2, y2)

        # Vértices
        for v, (x, y) in self.posiciones.items():
            self.canvas.create_oval(x-self.radio, y-self.radio,
                                    x+self.radio, y+self.radio,
                                    fill="lightblue")
            self.canvas.create_text(x, y, text=v)

    def dibujar_flecha(self, x1, y1, x2, y2):
        angle = math.atan2(y2 - y1, x2 - x1)
        x = x2 - self.radio * math.cos(angle)
        y = y2 - self.radio * math.sin(angle)

        self.canvas.create_line(
            x, y,
            x - 10 * math.cos(angle - math.pi / 6),
            y - 10 * math.sin(angle - math.pi / 6)
        )
        self.canvas.create_line(
            x, y,
            x - 10 * math.cos(angle + math.pi / 6),
            y - 10 * math.sin(angle + math.pi / 6)
        )

    # 🖱️ EVENTOS DE MOUSE
    def click_mouse(self, event):
        for v, (x, y) in self.posiciones.items():
            if (x - event.x)**2 + (y - event.y)**2 <= self.radio**2:
                self.vertice_arrastrando = v
                break

    def arrastrar(self, event):
        if self.vertice_arrastrando:
            self.posiciones[self.vertice_arrastrando] = (event.x, event.y)
            self.dibujar()

    def soltar(self, event):
        self.vertice_arrastrando = None


root = tk.Tk()
app = App(root)
root.mainloop()