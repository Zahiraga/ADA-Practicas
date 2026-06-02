from model import ModeloRutasAvanzado
from view import VistaMapaAvanzada
from controller import ControladorAvanzado

if __name__ == "__main__":
    print("Iniciando Sistema de Enrutamiento con SQL Server...")
    try:
        modelo = ModeloRutasAvanzado()  # Ya no recibe la ruta de SQLite
        vista = VistaMapaAvanzada()
        controlador = ControladorAvanzado(modelo, vista)

        vista.mainloop()

    except Exception as e:
        print(f"Error de conexión: {e}")
        print("Verifica que SQL Server esté ejecutándose y el nombre del servidor sea correcto.")