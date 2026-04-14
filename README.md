"""
README - Monolito Modular (Versión 2)
======================================
"""

# Monolito Modular - Versión 2

## Descripción

Esta es la **versión refactorizada** del sistema de gestión, donde la lógica está organizada en módulos independientes con separación clara de responsabilidades.

### Características

- Separación clara por dominios (usuarios, pedidos, pagos)
- Arquitectura de capas por módulo (modelo, repositorio, servicio, controlador)
- Interfaces entre módulos bien definidas
- Bajo acoplamiento, alta cohesión
- Fácil de mantener y extender
- Testeable

## Estructura

```
v2_monolito_modular/
├── app.py                 # Punto de entrada y configuración
├── requirements.txt       # Dependencias
├── common/               # Componentes compartidos
│   └── __init__.py      # Utilidades, interfaces, repositorios in-memory
├── users/               # Módulo de usuarios
│   ├── __init__.py
│   ├── model.py        # Definiciones de datos (Usuario, UsuarioCreate)
│   ├── repository.py   # Interfaz de persistencia
│   ├── service.py      # Lógica de negocio
│   └── controller.py   # Punto de entrada de APIs
├── orders/             # Módulo de pedidos
│   ├── __init__.py
│   ├── model.py
│   ├── repository.py
│   ├── service.py
│   └── controller.py
├── payments/           # Módulo de pagos
│   ├── __init__.py
│   ├── model.py
│   ├── repository.py
│   ├── service.py
│   └── controller.py
└── tests/              # Tests por módulo
    ├── test_users.py
    ├── test_orders.py
    └── test_payments.py
```

## Ejecución

```bash
cd v2_monolito_modular
pip install -r requirements.txt
python app.py
```

## Arquitectura

### Patrones Aplicados

1. **Arquitectura de Capas por Módulo**
   - Modelo: Definiciones de datos y lógica de dominio
   - Repositorio: Abstracción de persistencia
   - Servicio: Lógica de negocio e interacción entre módulos
   - Controlador: Punto de entrada para operaciones

2. **Inyección de Dependencias**
   - Las dependencias se inyectan en los servicios
   - Facilita testing y cambios de implementación

3. **Interfaces/Contratos**
   - Definición clara de lo que cada módulo expone
   - Reducción de acoplamiento

4. **Adaptadores**
   - Para comunicación entre módulos
   - Previene dependencias circulares

## Mejoras Sobre V1

### 1. Separación de Responsabilidades
- Cada módulo tiene una responsabilidad clara
- Cada capa tiene un propósito específico

### 2. Bajo Acoplamiento
- Los módulos se comunican a través de interfaces
- Cambios en un módulo afectan minimalmente a otros

### 3. Alta Cohesión
- El código relacionado está junto
- Fácil de entender y mantener

### 4. Testabilidad
- Componentes pueden ser testeados aisladamente
- Fácil crear mocks de dependencias

### 5. Extensibilidad
- Agregar nuevas funcionalidades es más fácil
- Menos riesgo de romper código existente

## Trade-offs

### Ventajas
- Mayor mantenibilidad
- Mejor testabilidad
- Código más limpio y organizado
- Fácil agregar nuevas funcionalidades

### Desventajas
- Más archivos y carpetas
- Requiere más coordinación entre módulos
- Puede ser excesivo para proyectos muy pequeños
- Requiere disciplina de los desarrolladores

## Comparación Detallada

Ver `docs/analisis_tecnico.md` y `docs/respuestas.md` para análisis completo.
