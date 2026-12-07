# v1.1
Base: AnexoEFT_MercaBox_JoseCardoza_RimskyFarias.zip. Autoría conservada.
- JSON oficiales sin cambios de bytes. Versiones originales de los dos scripts de carga preservadas como texto en docs/originales; no ejecutar esos respaldos.
- cargar.py y agregar_pedidos.py adaptados a preflight, recuperación de carga parcial y ausencia de drop. Payload oficial de diez pedidos conservado.
- ETL con validaciones previas, rechazo de duplicados conflictivos, uniones verificadas y fechas reales; IDs estables y upserts, retiro posterior de registros obsoletos sin eliminar colecciones. No atomicidad entre colecciones.
- CRUD con restauración del precio y verificación de origen; no se garantiza recuperación automática ante cierre abrupto o desconexión durante escritura.
- Q4 normalización Unicode en Python y agrupación/lookup en Atlas. Q3 no sustituye silenciosamente errores de conversión por cero.
- API: dos decimales, comparación con meta sin redondear, orden estable, lectura directa, manejo de errores y escucha local.
- .env.example, exclusiones Git, README, guía Charts, checklist, auditoría independiente y pruebas locales.
- Estado: código compilado y transformación local validada; la persistencia PyMongo, los endpoints Flask y Charts requieren validación real. No se incluyen capturas simuladas.
