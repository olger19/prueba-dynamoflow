from abc import ABC, abstractmethod
import re, logging

# Confirugacion basica para las advertencias
logging.basicConfig(level=logging.INFO)

class Operation(ABC):
    """
    Componente Base del Patrón Strategy.
    Define la interfaz común para todas las transformaciones y validaciones.
    Esta abstracción permite que el Manager procese cualquier operación 
    sin conocer su implementación interna (Desacoplamiento).
    """
    def __init__(self, field_name):
        # Estado de la operación: El nombre del campo sobre el que actuará.
        # Esto permite reutilizar la misma lógica para diferentes columnas (Adaptabilidad).
        self.field_name = field_name

    @abstractmethod
    def apply(self, record, issues):
        """
        Método de ejecución definido por el Patrón Template Method.
        
        :param record: dict - El registro de datos vivo (mutable) que fluye por el pipeline.
        :param issues: list - Acumulador de incidentes para evitar el descarte del registro.
        """
        pass
