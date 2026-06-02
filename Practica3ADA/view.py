import tkinter as tk
from tkinter import ttk, messagebox
import tkintermapview


class VistaMapaAvanzada(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Enrutamiento A* - ITCM")
        self.geometry("1000x700")
        self.config(bg="#f0f0f0")

        # --- PANEL IZQUIERDO (Controles oscuros y elegantes) ---
        self.panel_izq = tk.Frame(self, width=280, bg="#1e272e")
        self.panel_izq.pack(side=tk.LEFT, fill=tk.Y)
        self.panel_izq.pack_propagate(False)

        tk.Label(self.panel_izq, text="Planificador de Rutas", fg="white", bg="#1e272e",
                 font=("Arial", 16, "bold")).pack(pady=25)

        # Selectores
        tk.Label(self.panel_izq, text="Origen:", fg="#d2dae2", bg="#1e272e", font=("Arial", 10)).pack(anchor="w",
                                                                                                      padx=20)
        self.combo_origen = ttk.Combobox(self.panel_izq, state="readonly", width=28)
        self.combo_origen.pack(pady=5, padx=20)

        tk.Label(self.panel_izq, text="Destino:", fg="#d2dae2", bg="#1e272e", font=("Arial", 10)).pack(anchor="w",
                                                                                                       padx=20,
                                                                                                       pady=(15, 0))
        self.combo_destino = ttk.Combobox(self.panel_izq, state="readonly", width=28)
        self.combo_destino.pack(pady=5, padx=20)

        # Botón
        self.btn_buscar = tk.Button(self.panel_izq, text="Calcular Ruta", bg="#0be881", fg="#1e272e",
                                    font=("Arial", 11, "bold"), relief=tk.FLAT, pady=5)
        self.btn_buscar.pack(pady=30, padx=20, fill=tk.X)

        # Panel de Métricas
        tk.Label(self.panel_izq, text="Métricas del Algoritmo", fg="white", bg="#1e272e",
                 font=("Arial", 12, "bold")).pack(pady=(20, 10))

        self.lbl_distancia = tk.Label(self.panel_izq, text="Distancia: -- km", fg="#0fbcf9", bg="#1e272e",
                                      font=("Arial", 10), anchor="w")
        self.lbl_distancia.pack(fill=tk.X, padx=20, pady=5)

        self.lbl_nodos = tk.Label(self.panel_izq, text="Nodos Evaluados: --", fg="#0fbcf9", bg="#1e272e",
                                  font=("Arial", 10), anchor="w")
        self.lbl_nodos.pack(fill=tk.X, padx=20, pady=5)

        self.lbl_tiempo = tk.Label(self.panel_izq, text="Tiempo CPU: -- ms", fg="#0fbcf9", bg="#1e272e",
                                   font=("Arial", 10), anchor="w")
        self.lbl_tiempo.pack(fill=tk.X, padx=20, pady=5)

        # --- PANEL DERECHO (Mapa Interactivo) ---
        self.panel_der = tk.Frame(self)
        self.panel_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.map_widget = tkintermapview.TkinterMapView(self.panel_der, corner_radius=0)
        self.map_widget.pack(fill=tk.BOTH, expand=True)
        # Centrar la vista inicial en el territorio nacional
        self.map_widget.set_position(23.6345, -102.5528)
        self.map_widget.set_zoom(5)

        self.marcadores_actuales = []
        self.ruta_actual = None

    def actualizar_metricas(self, distancia, nodos, tiempo):
        self.lbl_distancia.config(text=f"Distancia: {distancia:.2f} km")
        self.lbl_nodos.config(text=f"Nodos Evaluados: {nodos}")
        self.lbl_tiempo.config(text=f"Tiempo CPU: {tiempo:.4f} ms")

    def dibujar_ruta_mapa(self, coordenadas_ruta, nombres_ciudades):
        for marcador in self.marcadores_actuales:
            marcador.delete()
        if self.ruta_actual:
            self.ruta_actual.delete()

        self.marcadores_actuales.clear()

        # Marcar las ciudades de la ruta
        for i, (lat, lon) in enumerate(coordenadas_ruta):
            # Origen y destino en rojo, escalas en azul
            color = "#ff3f34" if i == 0 or i == len(coordenadas_ruta) - 1 else "#0fbcf9"
            marcador = self.map_widget.set_marker(lat, lon, text=nombres_ciudades[i], marker_color_circle=color,
                                                  marker_color_outside=color)
            self.marcadores_actuales.append(marcador)

        # Trazar la línea
        if len(coordenadas_ruta) > 1:
            self.ruta_actual = self.map_widget.set_path(coordenadas_ruta, color="#ff3f34", width=4)

        # Enfocar la cámara en el origen
        self.map_widget.set_position(coordenadas_ruta[0][0], coordenadas_ruta[0][1])
        self.map_widget.set_zoom(6)

    def mostrar_error(self, mensaje):
        messagebox.showerror("Error de Búsqueda", mensaje)