from operations.normalizeAmountOperation import NormalizeAmountOperation
from operations.contextualFieldValidation import ContextualFieldValidation
from recordContextManager import RecordContextManager


def get_configured_manager():
    """
    Patrón Factory: Centraliza la instanciación y configuración del sistema.
    Separa la infraestructura de las reglas de negocio, permitiendo que el 
    sistema sea 'Altamente Adaptable' sin modificar el código core.
    """
    manager = RecordContextManager()

    # Inyección de Estrategias para 'order_event'
    # Observar cómo se reutiliza NormalizeAmountOperation para el campo 'amount'
    manager.register_context("order_event", [
        NormalizeAmountOperation("amount"),
        ContextualFieldValidation("order_id"),
        ContextualFieldValidation("customer_name")
    ])

    # Inyección de Estrategias para 'product_update'
    # Se demuestra flexibilidad aplicando la misma lógica al campo 'price'
    manager.register_context("product_update", [
        NormalizeAmountOperation("price"),
        ContextualFieldValidation("product_sku"),
        ContextualFieldValidation("is_active")
    ])
    
    return manager
