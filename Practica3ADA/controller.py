class ControladorAvanzado:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista
        self.ciudades_dict = {}

        self._inicializar_vista()

    def _inicializar_vista(self):
        # Llenar las cajas de selección con las ciudades de la BD
        self.ciudades_dict = self.modelo.obtener_lista_ciudades()
        nombres = sorted(list(self.ciudades_dict.keys()))
        self.vista.combo_origen['values'] = nombres
        self.vista.combo_destino['values'] = nombres

        # Conectar el clic del botón a la función de búsqueda
        self.vista.btn_buscar.config(command=self.ejecutar_busqueda)

        # Poner puntos en el mapa para todas las ciudades disponibles
        for nombre, cid in self.ciudades_dict.items():
            lat, lon = self.modelo.obtener_coordenadas(cid)
            self.vista.map_widget.set_marker(lat, lon, text=nombre, marker_color_circle="#808e9b",
                                             marker_color_outside="#808e9b")

    def ejecutar_busqueda(self):
        origen_nombre = self.vista.combo_origen.get()
        destino_nombre = self.vista.combo_destino.get()

        # Validaciones de la interfaz
        if not origen_nombre or not destino_nombre:
            self.vista.mostrar_error("Por favor, selecciona origen y destino.")
            return

        if origen_nombre == destino_nombre:
            self.vista.mostrar_error("El origen y destino no pueden ser la misma ciudad.")
            return

        id_origen = self.ciudades_dict[origen_nombre]
        id_destino = self.ciudades_dict[destino_nombre]

        # Solicitar cálculo al Modelo
        ruta_ids, distancia = self.modelo.buscar_ruta_a_star(id_origen, id_destino)

        if ruta_ids:
            # Preparar datos para que la Vista los dibuje
            coords = [self.modelo.obtener_coordenadas(cid) for cid in ruta_ids]
            nombres = [list(self.ciudades_dict.keys())[list(self.ciudades_dict.values()).index(cid)] for cid in
                       ruta_ids]

            # Enviar órdenes a la Vista
            self.vista.dibujar_ruta_mapa(coords, nombres)
            self.vista.actualizar_metricas(distancia, self.modelo.nodos_expandidos, self.modelo.tiempo_ejecucion)
        else:
            self.vista.mostrar_error("No se encontró una ruta viable entre estas ciudades.")