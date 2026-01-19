class RecordContextManager:
    """
    Orquestador Central: Implementa el patrón Pipeline y gestiona el registro de Estrategias.
    Actúa como el motor de procesamiento contextual para datos dinámicos.
    """
    
    def __init__(self):
        # Catálogo de contextos (Registry Pattern) para asociar tipos con operaciones.
        self.contexts = {}

    def register_context(self, context_type, operations):
        """
        Permite la alta adaptabilidad del sistema al permitir registrar nuevas 
        reglas de negocio en tiempo de ejecución sin modificar la clase.
        """
        self.contexts[context_type] = operations

    def process_stream(self, records):
        """
        Implementa el procesamiento de flujos mediante Generadores (Yield).
        Garantiza eficiencia en memoria (O(1)) independientemente del tamaño del dataset.
        """
        for record in records:
            record_type = record.get("__type__")
            issues = [] # Acumulador de incidentes por registro (Atomicidad)

            # --- Validación de Identidad (Robustez) ---
            # Un registro sin tipo no puede ser procesado contextualmente.
            # Se marca como INVALID para mantener la integridad del flujo de salida.
            if not record_type:
                issues.append("Error: El registro no contiene un '__type__' válido.")
                record['__status__'] = 'INVALID'  # <--- Aquí lo marcas como inválido
                record['__is_valid__'] = False
                yield record, issues
                continue # Saltamos al siguiente registro

            # Recuperación dinámica de operaciones (Strategy Pattern)
            ops = self.contexts.get(record_type, [])
            
            # Manejo de casos no configurados (Capacidad de Adaptación)
            if not ops and record_type:
                issues.append(f"Advertencia: Tipo desconocido '{record_type}'")
            
            # Ejecución secuencial del Pipeline
            # Cada 'op' es una instancia que cumple con la interfaz de Operation.
            for op in ops:
                op.apply(record, issues)

            # Enriquecimiento de metadatos (Post-procesamiento)
            # El estado final depende de la acumulación de errores en el pipeline.
            is_valid = len(issues) == 0

            record['__status__'] = 'VALID' if is_valid else 'INVALID'
            record['__is_valid__'] = is_valid
            
            # Cumplimiento de salida: Tupla (Registro, Problemas)
            yield record, issues