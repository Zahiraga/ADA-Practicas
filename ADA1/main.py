import os
import pickle
import tkinter as tk
from tkinter import ttk, messagebox, font
from typing import Optional

# 1. Estructura del Nodo
class NodoUsuario:
    """Representa un nodo en el árbol binario de búsqueda."""
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.izquierdo: Optional['NodoUsuario'] = None
        self.derecho: Optional['NodoUsuario'] = None


# 2. Lógica del Árbol Binario de Búsqueda
class ArbolUsuarios:
    """Maneja la lógica de inserción y validación de usuarios en el árbol."""
    def __init__(self):
        self.raiz: Optional[NodoUsuario] = None

    def registrar(self, user_id: str) -> bool:
        """Intenta registrar un nuevo ID. Retorna True si es exitoso, False si ya existe."""
        if self.raiz is None:
            self.raiz = NodoUsuario(user_id)
            return True
        return self._insertar_recursivo(self.raiz, user_id)

    def _insertar_recursivo(self, actual: NodoUsuario, user_id: str) -> bool:
        comparacion = self._comparar_ids(user_id, actual.user_id)

        if comparacion < 0:  # Menor
            if actual.izquierdo is None:
                actual.izquierdo = NodoUsuario(user_id)
                return True
            return self._insertar_recursivo(actual.izquierdo, user_id)
        elif comparacion > 0:  # Mayor
            if actual.derecho is None:
                actual.derecho = NodoUsuario(user_id)
                return True
            return self._insertar_recursivo(actual.derecho, user_id)
        else:
            return False  # El ID ya existe

    def _comparar_ids(self, id_nuevo: str, id_actual: str) -> int:
        """
        Evaluación inteligente para pruebas académicas:
        Compara matemáticamente si son números puros, de lo contrario, alfabéticamente.
        """
        try:
            num_nuevo = int(id_nuevo)
            num_actual = int(id_actual)
            if num_nuevo < num_actual: return -1
            if num_nuevo > num_actual: return 1
            return 0
        except ValueError:
            str_nuevo = id_nuevo.lower()
            str_actual = id_actual.lower()
            if str_nuevo < str_actual: return -1
            if str_nuevo > str_actual: return 1
            return 0

    def limpiar(self):
        """Elimina todos los nodos del árbol."""
        self.raiz = None


# 3 y 4. Lienzo de Dibujo e Interfaz Gráfica Principal
class RegistroUsuariosApp(tk.Tk):
    """Aplicación principal de Tkinter."""
    def __init__(self):
        super().__init__()
        self.archivo_datos = "usuarios_db.dat"
        self.arbol = self._cargar_arbol()

        self.title("Registro de Usuarios - Árbol Binario")
        self._centrar_ventana(900, 650)
        self.configure(bg="#F5F5F5")

        self._configurar_ui()

    def _centrar_ventana(self, ancho: int, alto: int):
        """Centra la ventana principal en la pantalla del usuario."""
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = int((pantalla_ancho / 2) - (ancho / 2))
        y = int((pantalla_alto / 2) - (alto / 2))
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _cargar_arbol(self) -> ArbolUsuarios:
        """Carga el árbol desde el archivo .dat si existe."""
        if os.path.exists(self.archivo_datos):
            try:
                with open(self.archivo_datos, "rb") as f:
                    return pickle.load(f)
            except Exception as e:
                print(f"Error al cargar datos: {e}")
        return ArbolUsuarios()

    def _guardar_arbol(self):
        """Persiste el estado actual del árbol en disco."""
        try:
            with open(self.archivo_datos, "wb") as f:
                pickle.dump(self.arbol, f)
        except Exception as e:
            print(f"Error al guardar el árbol: {e}")

    def _configurar_ui(self):
        # --- PANEL SUPERIOR ---
        panel_form = tk.Frame(self, bg="#F5F5F5", pady=15)
        panel_form.pack(side=tk.TOP, fill=tk.X)

        lbl_titulo = tk.Label(panel_form, text="Nuevo User ID:", bg="#F5F5F5", font=("Segoe UI", 12))
        lbl_titulo.pack(side=tk.LEFT, padx=(20, 5))

        self.txt_userid = ttk.Entry(panel_form, font=("Segoe UI", 12), width=15)
        self.txt_userid.pack(side=tk.LEFT, padx=5)
        self.txt_userid.bind("<Return>", lambda e: self._procesar_registro())

        btn_registrar = tk.Button(panel_form, text="Registrar", font=("Segoe UI", 10, "bold"),
                                  bg="#2196F3", fg="white", relief=tk.FLAT, padx=10, pady=5,
                                  cursor="hand2", command=self._procesar_registro)
        btn_registrar.pack(side=tk.LEFT, padx=5)

        btn_limpiar = tk.Button(panel_form, text="Limpiar Árbol", font=("Segoe UI", 10, "bold"),
                                bg="#F44336", fg="white", relief=tk.FLAT, padx=10, pady=5,
                                cursor="hand2", command=self._procesar_limpieza)
        btn_limpiar.pack(side=tk.LEFT, padx=5)

        # --- PANEL INFERIOR (Con Scroll y Panning) ---
        self.canvas_frame = tk.Frame(self)
        self.canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(self.canvas_frame, bg="white", scrollregion=(0, 0, 3000, 1500), highlightthickness=0)

        hbar = ttk.Scrollbar(self.canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        vbar = ttk.Scrollbar(self.canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=hbar.set, yscrollcommand=vbar.set)

        hbar.pack(side=tk.BOTTOM, fill=tk.X)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Configurar interactividad de arrastre (Panning)
        self.canvas.bind("<ButtonPress-1>", self._iniciar_arrastre)
        self.canvas.bind("<B1-Motion>", self._ejecutar_arrastre)

        # Centrar la vista inicial del scroll
        self.update_idletasks()
        self.canvas.xview_moveto(0.35)

        self._dibujar_arbol()

    # --- EVENTOS DE ARRASTRE DEL LIENZO ---
    def _iniciar_arrastre(self, event):
        self.canvas.scan_mark(event.x, event.y)

    def _ejecutar_arrastre(self, event):
        self.canvas.scan_dragto(event.x, event.y, gain=1)

    # --- LÓGICA DE NEGOCIO ---
    def _procesar_registro(self):
        user_id = self.txt_userid.get().strip()

        if not user_id:
            messagebox.showwarning("Error de Validación", "El ID de usuario no puede estar vacío.")
            return

        if self.arbol.registrar(user_id):
            messagebox.showinfo("Registro Exitoso",
                                f"El ID '{user_id}' ha sido registrado con éxito.")
            self._guardar_arbol()
            self._dibujar_arbol()
            self.txt_userid.delete(0, tk.END)
        else:
            messagebox.showerror("ID No Disponible", f"El ID '{user_id}' ya está en uso.")

        self.txt_userid.focus_set()

    def _procesar_limpieza(self):
        if self.arbol.raiz is None:
            messagebox.showinfo("Información", "El árbol ya está vacío.")
            return

        confirmacion = messagebox.askyesno(
            "Confirmar limpieza",
            "¿Estás seguro de que deseas eliminar todos los usuarios registrados?",
            icon=messagebox.WARNING
        )

        if confirmacion:
            self.arbol.limpiar()
            self._guardar_arbol()
            self._dibujar_arbol()
            messagebox.showinfo("Limpieza Exitosa", "Árbol limpiado correctamente.")

        self.txt_userid.focus_set()

    # --- DIBUJADO DEL ÁRBOL ---
    def _dibujar_arbol(self):
        self.canvas.delete("all")
        if self.arbol.raiz:
            self._dibujar_nodo(self.arbol.raiz, 1500, 40, 400)

    def _dibujar_nodo(self, nodo: NodoUsuario, x: int, y: int, x_offset: int):
        rect_height = 35
        vertical_spacing = 70

        # Conexiones
        if nodo.izquierdo:
            child_x = x - x_offset
            child_y = y + vertical_spacing
            self.canvas.create_line(x, y + rect_height / 2, child_x, child_y - rect_height / 2, width=2, fill="#B4B4B4")
            self._dibujar_nodo(nodo.izquierdo, child_x, child_y, max(70, int(x_offset * 0.5)))

        if nodo.derecho:
            child_x = x + x_offset
            child_y = y + vertical_spacing
            self.canvas.create_line(x, y + rect_height / 2, child_x, child_y - rect_height / 2, width=2, fill="#B4B4B4")
            self._dibujar_nodo(nodo.derecho, child_x, child_y, max(70, int(x_offset * 0.5)))

        # Nodos
        font_obj = font.Font(family="Segoe UI", size=10, weight="bold")
        text_width = font_obj.measure(nodo.user_id)
        rect_width = max(80, text_width + 30)

        x1, y1 = x - rect_width / 2, y - rect_height / 2
        x2, y2 = x + rect_width / 2, y + rect_height / 2

        self._crear_rectangulo_redondeado(x1, y1, x2, y2, radius=15, fill="#2196F3", outline="")
        self.canvas.create_text(x, y, text=nodo.user_id, fill="white", font=font_obj)

    def _crear_rectangulo_redondeado(self, x1, y1, x2, y2, radius=25, **kwargs):
        """Simula el fillRoundRect creando un polígono suavizado."""
        points = [x1 + radius, y1, x1 + radius, y1, x2 - radius, y1, x2 - radius, y1,
                  x2, y1, x2, y1 + radius, x2, y1 + radius, x2, y2 - radius, x2, y2 - radius,
                  x2, y2, x2 - radius, y2, x2 - radius, y2, x1 + radius, y2, x1 + radius, y2,
                  x1, y2, x1, y2 - radius, x1, y2 - radius, x1, y1 + radius, x1, y1 + radius, x1, y1]
        return self.canvas.create_polygon(points, **kwargs, smooth=True)

if __name__ == "__main__":
    app = RegistroUsuariosApp()
    app.mainloop()