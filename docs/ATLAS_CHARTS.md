# Configuración de los nueve gráficos (C5 y C6)
Nombre exacto: **MercaBox – Panel de ventas**. Crear dos fuentes de datos: `mercabox_analitica.pedidos_limpios` (PL) y `mercabox_analitica.detalle_ventas` (DV). Usar exclusivamente estas dos fuentes.

| ID | Título sugerido (nombre obligatorio + meta) | Tipo | Fuente | Configuración |
|---|---|---|---|---|
| K1 | Ventas totales (Meta ≥ $110.000.000) | Number | PL | SUM total, filtro estado = Completado, CLP |
| K2 | Ticket promedio (Meta ≥ $100.000) | Number | PL | MEAN total, filtro estado = Completado, CLP, 2 decimales |
| K3 | Tasa de conversión % (Meta ≥ 80%) | Number | PL | MEAN completado, multiplicador 100 + sufijo %, 2 decimales |
| K4 | Pedidos de clientes nuevos % (Meta ≥ 25%) | Number | PL | MEAN cliente_nuevo, multiplicador 100 + sufijo %, 2 decimales |
| V1 | Ventas por mes | Line | DV | X mes (orden cronológico ascendente), Y SUM monto |
| V2 | Ventas por categoría | Column | DV | X categoria, Y SUM monto, descendente |
| V3 | Ventas por región | Column | DV | X region, Y SUM monto, descendente |
| V4 | Ventas por campaña | Column | DV | X campana, Y SUM monto, incluir Sin campaña |
| V5 | Top 10 clientes | Table | PL | Agrupar cliente_nombre y region, SUM total; filtro estado Completado; ordenar SUM total DESC, límite 10 después de agrupar |

- K3/K4 usan TODOS los pedidos, no aplicar filtro Completado. Si se usa formato porcentual nativo que ya multiplica por 100, no multiplicar otra vez. Metas de formato condicional sobre promedios crudos: 0.80 y 0.25 (si Charts permite); sobre valores escalados: 80 y 25.
- V5: verificar que el límite opere sobre el ranking agregado, no sobre pedidos crudos. No aplicar `$limit:10` antes de sumar. En el anexo no se repite la combinación cliente_nombre + region; si cambia el dataset agrupar por cliente_id también. Confirmar el orden final de la tabla.
- Filtro de dashboard `region` en ambas fuentes y todos los gráficos; comprobar una selección regional y restaurar todas antes de la prueba. Usar configuración de refresco automático disponible y guardar captura del intervalo. No prometer refresco instantáneo en M0.
- Layout recomendado: cuatro KPI arriba, V1/V2 y V3/V4 en dos filas, V5 abajo a ancho suficiente. Guardar dashboard y evidencia de cada configuración. Verificar antes de agregar pedidos.
- V1–V5 responden P1–P5 en ese orden. Los archivos `resultados/esperado_*.json` contienen los importes para contrastar los gráficos. Interpretar diferencias entre regiones y campañas; comparar ventas por campaña no demuestra causalidad ni efecto incremental sin exposición, duración o contrafactual.
- Para la justificación propia, evaluar: integración directa Atlas, filtros, actualizaciones, y agregación/formatos del gráfico. Explicar por qué cada tipo elegido se ajusta a su objetivo. No copiar una conclusión generada.
