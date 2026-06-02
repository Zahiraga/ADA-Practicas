import pyodbc
import math
import time
import networkx as nx


class ModeloRutasAvanzado:
    def __init__(self):
        # Configuración de tu conexión a SQL Server
        # Ajusta 'SERVER_NAME' por el nombre de tu servidor local (ej. 'localhost\SQLEXPRESS' o 'LAPTOP-XYZ')

        self.conexion_str = (
            r"DRIVER={ODBC Driver 17 for SQL Server};"
            r"SERVER=DESKTOP-SS642OH\SQLEXPRESS;"
            r"DATABASE=bdRutasAStar;"
            r"UID=sa;"
            r"PWD=Carlos"
        )
        self.grafo = nx.Graph()
        self.nodos_expandidos = 0
        self.tiempo_ejecucion = 0
        self._cargar_datos()

    def _cargar_datos(self):
        # Conexión profesional usando pyodbc
        conn = pyodbc.connect(self.conexion_str)
        cursor = conn.cursor()

        # Cargar nodos
        cursor.execute("SELECT id, nombre, latitud, longitud FROM ciudades")
        for fila in cursor.fetchall():
            self.grafo.add_node(fila.id, nombre=fila.nombre, pos=(fila.latitud, fila.longitud))

        # Cargar aristas
        cursor.execute("SELECT origen_id, destino_id, distancia_km FROM vuelos")
        for fila in cursor.fetchall():
            self.grafo.add_edge(fila.origen_id, fila.destino_id, weight=fila.distancia_km)

        conn.close()

    def heuristica_haversine(self, lat1, lon1, lat2, lon2):
        R = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(
            dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def buscar_ruta_a_star(self, origen_id, destino_id):
        self.nodos_expandidos = 0
        inicio_tiempo = time.perf_counter()

        try:
            def h(n1, n2):
                self.nodos_expandidos += 1
                nodo1 = self.grafo.nodes[n1]['pos']
                nodo2 = self.grafo.nodes[n2]['pos']
                return self.heuristica_haversine(nodo1[0], nodo1[1], nodo2[0], nodo2[1])

            ruta = nx.astar_path(self.grafo, origen_id, destino_id, heuristic=h, weight='weight')
            distancia_total = nx.path_weight(self.grafo, ruta, weight='weight')

            self.tiempo_ejecucion = (time.perf_counter() - inicio_tiempo) * 1000

            return ruta, distancia_total
        except nx.NetworkXNoPath:
            return None, 0

    def obtener_lista_ciudades(self):
        return {data['nombre']: n for n, data in self.grafo.nodes(data=True)}

    def obtener_coordenadas(self, id_ciudad):
        return self.grafo.nodes[id_ciudad]['pos']