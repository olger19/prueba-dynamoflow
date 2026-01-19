from operation import Operation

class ContextualFieldValidation(Operation):
    """
    Operación de Validación: Verifica la integridad de campos específicos.
    Implementa Inyección de Dependencias a través de 'validator_func' para
    lograr una alta capacidad de adaptación a reglas de negocio dinámicas.
    """
    def __init__(self, field_name, validator_func=None, error_msg="Validacion fallida"):
        super().__init__(field_name)
        # Permite extender la lógica de validación sin modificar esta clase (Principio Open/Closed)
        self.validator_func = validator_func
        self.error_msg = error_msg
    
    def apply(self, record, issues):
        """
        Ejecuta la validación lógica sobre el registro.
        
        :param record: dict - Datos actuales del pipeline.
        :param issues: list - Acumulador de errores de validación.
        """
        val = record.get(self.field_name)

        # Validación de presencia: Garantiza que los campos críticos existan
        if val is None or val == "":
            issues.append(f"Error: Campo obligatorio '{self.field_name}' faltante o vacío.")
            # No retornamos error fatal para permitir que el pipeline siga procesando otros campos
            return

        # Validación lógica extendida: Si se proporcionó una función, se ejecuta
        # Esto permite validar formatos específicos (Regex) o rangos numéricos.
        if self.validator_func and not self.validator_func(val):
            issues.append(f"Error en '{self.field_name}': {self.error_msg}")
