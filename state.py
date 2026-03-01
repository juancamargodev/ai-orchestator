from contracts.state_contract import State, MeetingState

initial_state = State(
    meeting=MeetingState(
        notes="""
        El cliente quiere una aplicación web para gestionar inventario de una tienda.
        Necesidades principales:
        - Registrar productos con nombre, precio, cantidad y categoría
        - Ver el inventario con filtros por categoría y búsqueda por nombre
        - Recibir alertas cuando un producto baje de stock mínimo
        - Exportar el inventario a Excel
        - Acceso con usuario y contraseña (solo admin por ahora)
        Restricciones:
        - Presupuesto limitado, preferir tecnologías open source
        - Debe funcionar en navegador, sin app móvil por ahora
        - El equipo solo conoce Python y JavaScript
        """
    )
)