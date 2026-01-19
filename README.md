## Arquitectura del Sistema
La solución DynamoFlow se basa en una arquitectura modular diseñada para el procesamiento de flujos de datos heterogéneos. El diseño se fundamenta en la combinación de tres pilares arquitectónicos:

###### A. Pipeline de Procesamiento (Flujo de Datos)
    
El sistema opera como una tubería (pipeline) secuencial. Cada registro que ingresa al RecordContextManager atraviesa una serie de etapas de transformación y validación. Este enfoque permite que un registro sea procesado íntegramente en un solo paso, acumulando metadatos sobre su calidad sin interrumpir el flujo de los registros subsiguientes.

###### B. Patrón Strategy (Desacoplamiento)
    
Se ha implementado el Patrón Strategy para gestionar las reglas de negocio.

- Independencia del Motor: El RecordContextManager (el motor) actúa como un orquestador agnóstico; no contiene lógica sobre cómo limpiar un monto o validar un ID.

- Independencia de las Reglas: Las operaciones (NormalizeAmountOperation, ContextualFieldValidation) solo conocen su tarea atómica.

- Beneficio: Este desacoplamiento total permite añadir, eliminar o modificar reglas de negocio en el archivo de configuración sin necesidad de alterar una sola línea de código en el motor principal, cumpliendo con el Principio de Abierto/Cerrado.

###### C. Eficiencia mediante Generadores (yield)
    
Para garantizar la robustez ante grandes volúmenes de datos (Big Data), el motor utiliza el protocolo de iteración de Python mediante la instrucción yield.

- Consumo de Memoria Constante: A diferencia de las funciones que devuelven listas completas, el uso de generadores permite procesar los registros de uno en uno (Lazy Evaluation).
    
- Escalabilidad: Esto asegura que la huella de memoria sea de $O(1)$ respecto al tamaño del conjunto de datos, permitiendo que el sistema procese millones de registros con el mismo consumo de RAM que si procesara diez.

###### D. Patrón Template Method (Consistencia)
    
Mediante la clase base abstracta Operation, se define un esqueleto de ejecución. Todas las estrategias de validación y transformación están obligadas a implementar el método .apply(), lo que garantiza que el Pipeline pueda invocar cualquier operación de forma polimórfica y segura.

## Justificación de Decisiones de Diseño

Diseño del Sistema de Reglas y Magic

#### 1. Discuta las ventajas y desventajas especificas de este enfoque comparado con:
	
- Usar una lista de funciones puras para cada operacion: 
    1. Ventaja: El uso de clases operativas (el patrón Strategy) permite encapsular el estado. A diferencia de una función pura, que debe tomar todos los parámetros en cada llamada, esta clase almacena su configuración (por ejemplo, el nombre del campo o los mensajes de error) en su constructor __init__. Esto facilita la reutilización, ya que la misma clase se puede instanciar con diferentes configuraciones para diferentes contextos.

    2. Desventaja: Es que introduce una ligera sobrecarga de memoria al crear objetos en lugar de punteros a funciones, y requiere una estructura de herencia (boilerplate) un poco más extensa.

- Un enfoque basado en la biblioteca eval() o la manipulacion de cadenas para la logica de las reglas.
    1. Ventajas del enfoque basado en clases: la principal ventaja es la seguridad. eval() permite ejecutar código arbitrario y, si los datos provienen de fuentes externas, esto supone un grave riesgo de inyección de código. Además, las clases permiten escribir la lógica de forma tipificada y estructurada, lo que facilita su estudio y mantenimiento, y evita que la lógica quede oculta en cadenas complejas y difíciles de rastrear.
        
    2. Desventajas: El uso de eval() podría parecer más "flexible" inicialmente al permitir reglas escritas en texto plano, pero esa flexibilidad sacrifica la robustez y el rendimiento del sistema, ya que interpretar strings es más costoso que ejecutar lógica precompilada.

#### 2. Para la NormalizeAmountOperation: 
    
- ¿Como se aseguraria de que esta operacion sea verdaderamente flexible para cualquier campo numeric, y no  solo para amount o price? 
    La flexibilidad se garantiza mediante la parametrización del estado de la operación. En lugar de "hardcodear" (escribir fijamente) los nombres de los campos dentro de la lógica, la clase recibe el nombre del campo objetivo a través de su constructor.
    
    ```python
    # La flexibilidad radica en que el 'field_name' es dinámico
    operacion_precio = NormalizeAmountOperation("price")
    operacion_impuesto = NormalizeAmountOperation("tax_value")
    ```
    Esto permite que la misma lógica de limpieza (Regex, reemplazo de comas por puntos) sea aplicada a cualquier clave del diccionario, cumpliendo con el principio de Responsabilidad Única.
    
- ¿Como manejaria el caso donde el campo a normalizar no existe en el registro? Piense en el estado de la operacion versus el estado del registro.
    
    Para garantizar que el sistema sea robusto y no se detenga ante datos incompletos, se implementa una comprobación inicial usando el método .get() del diccionario. Si el campo no existe:

    - Se registra una advertencia en la lista de issues.

    - Se asigna un valor por defecto (None) al campo en el registro para mantener la estructura esperada.

    - Se realiza un return temprano para evitar procesamientos innecesarios sobre un valor nulo.

    Esta es la clave de la adaptabilidad del sistema:

    1. Estado de la Operación (Inmutable): Es la configuración de la regla (ej. "Yo soy un validador del campo is_active"). Este estado se define al inicio y no cambia durante el procesamiento de los 1,000 registros. Garantiza la consistencia.

    2. Estado del Registro (Mutable): Es el dato dinámico que fluye por el pipeline. El registro entra "sucio" y sale "enriquecido" con transformaciones y estados (__status__).
    
    Al separar estas dos entidades, logramos que el sistema sea escalable: podemos procesar millones de registros (estado dinámico) usando siempre las mismas instancias de reglas (estado estático), optimizando el uso de recursos.

## Manejo de Casos Especiales

Campos Comentados/Ausentes: El caso del campo 'is_active' comentado en el test se maneja mediante ContextualFieldValidation, que identifica la ausencia y marca el registro como INVALID de forma segura.

Registros Vacíos: Se implementó una validación de identidad inicial que detecta registros sin __type__, garantizando que la basura en la entrada no cause excepciones en el procesador.

