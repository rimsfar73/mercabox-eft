# MercaBox — EFT BDY0101 | v1.1
**José Cardoza · Rimsky Farías** — Bases de Datos No Relacionales.

Solución de laboratorio: JSON → MongoDB Atlas (`mercabox`) → PyMongo/Pandas → `mercabox_analitica` → Atlas Charts / API Flask. Sin Docker ni NiFi. El EFT es independiente de ContentFlow.

## 1. Preparar Windows (PowerShell)
Descomprimir el ZIP, abrir la carpeta `MercaBox_EFT_v1.1` en VS Code (opcional) o PowerShell. Ejecutar desde la raíz, donde está este README.

```powershell
py --version
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r datos\requirements.txt
Copy-Item .env.example .env
notepad .env
```
Usar Python 3.11–3.13 como entorno recomendado; no se requiere activar el venv. Reemplazar la URI de ejemplo por la real de Atlas. Si la clave contiene caracteres especiales, codificarlos para URI. No publicar `.env`. Si ya existe una variable de entorno `MONGO_URI`, esta tiene prioridad sobre `.env`; verificar que apunte al clúster correcto (no imprimirla). No usar credenciales de prácticas anteriores. En VS Code, seleccionar `.venv\Scripts\python.exe` como intérprete si se necesita.

## 2. Atlas (C2)
Crear proyecto aislado MercaBox y clúster gratuito M0. En Database Access crear usuario con `readWrite` en `mercabox` y `mercabox_analitica` (ambas bases); evitar atlasAdmin. Agregar IP actual en Network Access. En Connect → Drivers copiar URI. Completar `.env`. No usar acceso abierto a toda Internet si basta la IP actual.

## 3. Validación offline (no cambia Atlas)
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe datos\validar.py --local
```
Los archivos `resultados/esperado_*.json` contienen referencias calculadas localmente, no resultados reales de Atlas.

## 4. Carga, consultas y CRUD (C2)
Ejecutar solo una vez al inicio del laboratorio (la carga segura admite repetición sobre la misma base inicial). No ejecutar cargar.py después de agregar los diez pedidos: rechazará la actualización para protegerla.
```powershell
.\.venv\Scripts\python.exe datos\cargar.py | Tee-Object evidencias\01_carga.txt
.\.venv\Scripts\python.exe datos\consultas.py | Tee-Object evidencias\02_consultas.txt
.\.venv\Scripts\python.exe datos\crud.py | Tee-Object evidencias\03_crud.txt
```
Capturar configuración de clúster, usuario (sin claves), red y Data Explorer (200 clientes, 60 productos, 1525 pedidos). Q1–Q4 consultan el origen, por tanto incluyen duplicados; las ventas analíticas se calculan con el ETL limpio. CRUD inserta, lee y borra un cliente de prueba, cambia el precio de prod_1 y luego lo restaura. Si una interrupción deja datos alterados, el preflight de los scripts detiene la ejecución; revisar manualmente antes de continuar. No ejecutar en paralelo con el ETL.

## 5. ETL (C4) y validación ANTES
```powershell
.\.venv\Scripts\python.exe datos\etl.py | Tee-Object evidencias\04_etl_antes.txt
.\.venv\Scripts\python.exe datos\validar.py | Tee-Object evidencias\05_atlas_antes.txt
```
Repetir ambas instrucciones para acreditar idempotencia; usar archivos `06_etl_repetido.txt` y `07_atlas_repetido.txt`. Verificar que el comando termine correctamente antes de avanzar (`$LASTEXITCODE` debe ser 0). Se valida todo el origen y la salida antes de escribir; se usan IDs deterministas, upserts en lotes y eliminación exclusiva de IDs obsoletos. No se elimina ninguna colección. No es una transacción entre ambas colecciones: ejecutar sin escritores concurrentes, si falla repetir ETL y validar antes de consultar o capturar gráficos. Los 25 duplicados equivalentes se resuelven por orden de `_id`.

## 6. API Flask (C3)
En una segunda ventana PowerShell desde la raíz:
```powershell
.\.venv\Scripts\python.exe datos\api.py
```
Abrir `http://127.0.0.1:5000/kpis` y `http://127.0.0.1:5000/top-productos` en navegador. Capturar ambos endpoints. En la primera ventana se puede ejecutar:
```powershell
Invoke-RestMethod http://127.0.0.1:5000/kpis | ConvertTo-Json -Depth 8 | Tee-Object evidencias\08_api_kpis_antes.json
Invoke-RestMethod http://127.0.0.1:5000/top-productos | ConvertTo-Json -Depth 8 | Tee-Object evidencias\09_api_top_antes.json
```
La API consulta Atlas en cada petición; no sirve JSON locales. Usa `.env` real para evitar solicitudes interactivas. Detener con Ctrl+C cuando corresponda.

## 7. Atlas Charts (C5)
Seguir `docs/ATLAS_CHARTS.md`. Configurar fuentes desde `mercabox_analitica`, 9 gráficos, nombre del dashboard exacto, filtro regional, metas en títulos, Top 10 descendente, actualización automática. Guardar evidencia ANTES con todas las regiones seleccionadas. **No agregar los diez pedidos hasta guardar el dashboard ANTES.**

## 8. Actualización (C6)
```powershell
.\.venv\Scripts\python.exe datos\agregar_pedidos.py | Tee-Object evidencias\10_agregar_pedidos.txt
.\.venv\Scripts\python.exe datos\etl.py | Tee-Object evidencias\11_etl_despues.txt
.\.venv\Scripts\python.exe datos\validar.py | Tee-Object evidencias\12_atlas_despues.txt
```
Repetir ETL/validación para comprobar no duplicación. Verificar API DESPUÉS y capturar los KPI del dashboard cuando reflejen la actualización real. M0 puede aplicar caché/intervalo de refresco: revisar el estado de Charts y no confundir captura previa con evidencia posterior. Mantener el clúster disponible. Si solo se actualiza una vista previa, identificarla como tal y registrar la limitación.

| Métrica | Antes | Después |
|---|---:|---:|
| Pedidos origen | 1525 | 1535 |
| Pedidos limpios | 1500 | 1510 |
| Pedidos completados | 1219 | 1229 |
| Detalle ventas | 2103 | 2113 |
| K1 | 117482100 | 119065900 |
| K2 | 96375.80 | 96880.31 |
| K3 | 81.27% | 81.39% |
| K4 | 21.67% | 21.72% |

## 9. Entrega
Revisar `docs/RUBRICA.md`, preparar informe PDF máximo 10 páginas (sin portada ni anexos), incluir línea de tiempo de una página como anexo. Repositorio GitHub/GitLab con README, código y capturas. Ambos estudiantes suben el mismo informe y URL en AVA. No subir URI, claves, `.env` o capturas con credenciales. Revisar `git status` y `git diff --cached` antes de commit. Revisar permisos de repo para docente.

**Uso de IA según pauta:** declarar ayuda de IA para dudas de código/diagramas/redacción y verificar el trabajo. Las ideas, análisis, justificaciones, conclusiones y reflexión deben ser elaborados por los estudiantes; la IA no redacta conclusiones ni reflexión. Los resultados locales no sustituyen ejecución real.
