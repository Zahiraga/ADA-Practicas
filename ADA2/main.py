import tkinter as tk
from tkinter import messagebox

# -----------------------------------------
# Variables Globales
# -----------------------------------------
lista_datos = []


# -----------------------------------------
# Algoritmo Quick Sort
# -----------------------------------------
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)


# -----------------------------------------
# Lógica de la Interfaz Gráfica
# -----------------------------------------
def agregar_numero():
    entrada = entry_data.get().strip()
    try:
        # Validar que no esté vacío y sea un número
        if not entrada:
            return

        numero = int(entrada)
        lista_datos.append(numero)

        # Actualizar la etiqueta mostrando la lista actual
        lbl_original_data.config(text=f"Datos ingresados:\n{lista_datos}")

        # Limpiar la entrada para el siguiente número
        entry_data.delete(0, tk.END)
        entry_data.focus()  # Regresa el cursor a la caja de texto

        # Limpiar el resultado si es que había uno previo
        lbl_sorted_data.config(text="Resultado del ordenamiento:\n-")

    except ValueError:
        messagebox.showerror("Error", "¡Solo se valen números enteros!")
        entry_data.delete(0, tk.END)


def ejecutar_ordenamiento():
    if len(lista_datos) == 0:
        messagebox.showwarning("Advertencia", "No hay datos para ordenar. Agrega algunos primero.")
        return

    # Aplicar Quick Sort a la lista global
    sorted_list = quicksort(lista_datos)

    # Mostrar el resultado
    lbl_sorted_data.config(text=f"Resultado del ordenamiento:\n{sorted_list}")


def limpiar_todo():
    global lista_datos
    lista_datos = []
    lbl_original_data.config(text="Datos ingresados:\n[]")
    lbl_sorted_data.config(text="Resultado del ordenamiento:\n-")
    entry_data.delete(0, tk.END)


# -----------------------------------------
# Configuración de la Ventana Principal
# -----------------------------------------
root = tk.Tk()
root.title("Práctica 2: Quick Sort")
root.geometry("450x400")
root.config(padx=20, pady=20)

instrucciones = tk.Label(root, text="Ingresa un número y presiona 'Agregar':", font=("Arial", 10))
instrucciones.pack(pady=(0, 5))

# Caja de texto
entry_data = tk.Entry(root, width=20, font=("Arial", 14), justify="center")
entry_data.pack(pady=5)
# Permite agregar el número presionando la tecla "Enter"
root.bind('<Return>', lambda event: agregar_numero())

# Botones
frame_botones = tk.Frame(root)
frame_botones.pack(pady=10)

btn_add = tk.Button(frame_botones, text="Agregar", command=agregar_numero, bg="#2196F3", fg="white", width=10)
btn_add.grid(row=0, column=0, padx=5)

btn_sort = tk.Button(frame_botones, text="Ordenar", command=ejecutar_ordenamiento, bg="#4CAF50", fg="white", width=10,
                     font=("Arial", 10, "bold"))
btn_sort.grid(row=0, column=1, padx=5)

btn_clear = tk.Button(frame_botones, text="Limpiar", command=limpiar_todo, bg="#f44336", fg="white", width=10)
btn_clear.grid(row=0, column=2, padx=5)

# Áreas de resultados
lbl_original_data = tk.Label(root, text="Datos ingresados:\n[]", fg="blue", justify="center", wraplength=400,
                             font=("Arial", 11))
lbl_original_data.pack(pady=15)

lbl_sorted_data = tk.Label(root, text="Resultado del ordenamiento:\n-", fg="green", font=("Arial", 11, "bold"),
                           justify="center", wraplength=400)
lbl_sorted_data.pack(pady=10)

# Iniciar el bucle de la aplicación
root.mainloop()