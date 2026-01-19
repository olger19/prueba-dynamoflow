from config import get_configured_manager

manager = get_configured_manager()

# --- Ejecución ---
records = [
    # --- Casos ---
    # validos
    # no validos
    {
        "__type__": "order_event",
        "order_id": "ORD789",
        "customer_name": "Luis Vargas",
        "amount": "123,45 EUR",
        "timestamp": "2024-10-26t14:00:00z"
    },
    {
        "__type__": "order_event",
        "order_id": "ORD100",
        "customer_name": "Bob el Constructor",
        "amount": "no_es_un_numero",
        "timestamp": "2024-13-01t25:61:00z"
    },
    {
        "__type__": "product_update",
        "product_sku": "SKU_P002",
        "price": None,
        "is_active": "False",
    },
    {
        "__type__": "product_update",
        "product_sku": "SKU_P003",
        "price": "25.00",
        # 'is_active'
    },
    {}
] 

for result_tuple in manager.process_stream(records):
    # Salida detallada
    print(f"OUTPUT (Tuple): {result_tuple}")
    
    record, issues = result_tuple
    status = record.get('__status__')
    
    print(f"[{status}] Registro: {record.get('order_id') or record.get('product_sku') or 'Sin ID'}")
    if issues:
        print(f" Problemas: {issues}")
    print("-" * 60)