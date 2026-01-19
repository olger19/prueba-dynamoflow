from operation import Operation, re, logging

class NormalizeAmountOperation(Operation):
    """
    Operación de transformación: Normaliza campos monetarios.
    Demuestra Adaptabilidad al manejar diversos formatos de entrada (strings, comas, símbolos).
    """
    def apply(self, record, issues):
        # Uso de .get() para evitar KeyErrors, asegurando Robustez
        val = record.get(self.field_name)

        # Manejo de campos ausentes: Se notifica pero no se detiene el flujo
        if val is None:
            issues.append(f"Advertencia: Campo '{self.field_name}' faltante para la normalizacion.")
            record[self.field_name] = None
            return

        try:
            # Lógica de limpieza multietapa (Pipeline interno)
            val_str = str(val) # Conversion a string por seguridad par poder manejar operadores como replace
            val_str = val_str.replace(',', '.') 

            # Expresión regular para aislar la magnitud numérica del símbolo de moneda
            # Esto evita el uso de eval() y aumenta la seguridad
            nums = re.findall(r"[\d\.]+", val_str) # Regex para eliminar simbolos de moneda EUR
            if not nums:
                raise ValueError("No se han encontrado numeros.")
            
            # Conversión explícita a float para asegurar consistencia en tipos de datos
            clean_val = float(nums[0])
            record[self.field_name] = clean_val

        except Exception as e:
            # Logging técnico para el desarrollador
            logging.warning(f"Error normalizando '{self.field_name}': {e}")
            # Enriquecimiento de issues para el reporte de negocio final
            issues.append(f"Error de formato en '{self.field_name}': {val}")
            # Fallback: Se mantiene el registro con valor None para no perderlo
            record[self.field_name] = None

        