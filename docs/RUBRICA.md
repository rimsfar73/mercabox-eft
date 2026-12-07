# Checklist de evaluación EFT BDY0101
Fuente: EFT_BDY0101_Estudiante.docx. Pendientes reales hasta que se ejecuten y documenten.

| Criterio | Peso | Evidencia necesaria |
|---|---:|---|
| C1 | 10% | 4 ventajas y 4 limitaciones NoSQL, 4 situaciones de carga con ejemplos empresariales concretos; justificación propia |
| C2 | 25% | M0, usuario y acceso red, 3 conteos, Q1–Q4, C/R/U/D (código y resultados) |
| C3 | 10% | Capturas de GET /kpis y GET /top-productos consultando Atlas |
| C4 | 20% | T1–T6 justificadas, cantidades antes/después, dos colecciones y diagrama completo |
| C5 | 20% | 9 gráficos, filtro región, metas en títulos, 5 respuestas P1–P5, 5 tipos justificados y 4 características de Atlas Charts |
| C6 | 15% | ETL repetible, refresco automático, 10 pedidos, dashboard antes/después, decisiones por KPI y análisis cuantitativo |

## Transformaciones: referencia verificable
| T | Regla | Antes | Después de demo |
|---|---|---|---|
| T1 | cliente_id + fecha | 1525→1500 | 1535→1510 |
| T2 | strip + title | 17→7 regiones | 17→7 |
| T3 | precio_unitario numérico | 270 textos de 2601 ítems únicos; cero nulos | 270 de 2611; cero nulos |
| T4 | fecha BSON Date + mes | 1500 fechas | 1510 |
| T5 | explode + productos/clientes | 2601 ítems; 2103 completados | 2611; 2113 |
| T6 | total, completado, cliente_nuevo | 1500 pedidos; 1219 completados | 1510; 1229 |

## Informe (máximo 10 páginas, sin portada ni anexos)
1. Objetivos. 2. Descripción de necesidad. 3. Proceso completo (configuración, consultas, CRUD, API, Charts). 4. Transformación. 5. Dashboard. 6. Diagrama. 7. Análisis y reflexión propia. Anexo: línea de tiempo (1 página). Portada con integrantes, docente, asignatura y sección; índice y paginación. Declarar uso de IA de acuerdo con pauta. No generar ni delegar conclusiones o reflexión.

## Diagrama de referencia técnica
```mermaid
flowchart LR
 A[JSON oficiales] --> B[cargar.py] --> C[(mercabox)]
 C --> D[consultas.py]
 C --> E[crud.py]
 C --> F[etl.py: PyMongo y Pandas T1-T6]
 F --> G[(mercabox_analitica)]
 G --> H[Atlas Charts: 9 gráficos y filtro]
 G --> I[Flask API: /kpis y /top-productos]
 J[agregar_pedidos.py] --> C
```
