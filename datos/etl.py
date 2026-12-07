"""ETL T1-T6 de MercaBox. Transformación pura y carga repetible sin drop."""
import math
import pandas as pd
from conexion import get_client, titulo
from dataset import leer, fase_origen

CAMPOS_PEDIDOS = ['pedido_id','cliente_id','cliente_nombre','region','fecha','mes','estado','campana','total','completado','cliente_nuevo']
CAMPOS_DETALLE = ['pedido_id','mes','region','campana','producto','categoria','cantidad','precio_unitario','monto']


def exigir(cond, mensaje):
    if not cond:
        raise ValueError(mensaje)


def transformar(data):
    pedidos = pd.DataFrame(data['pedidos']).rename(columns={'_id':'pedido_id'})
    clientes = pd.DataFrame(data['clientes']).rename(columns={'_id':'cliente_id','nombre':'cliente_nombre'})
    productos = pd.DataFrame(data['productos']).rename(columns={'_id':'producto_id','nombre':'producto'})
    exigir(all(not d.empty for d in (pedidos, clientes, productos)), 'Origen vacío')
    exigir(not pedidos[['pedido_id','cliente_id','fecha','estado']].isna().any().any(), 'Campos de pedido incompletos')
    exigir(pedidos.pedido_id.is_unique and clientes.cliente_id.is_unique and productos.producto_id.is_unique,'IDs repetidos')
    stats = {'pedidos_origen':len(pedidos),'clientes':len(clientes),'productos':len(productos), 'items_origen':sum(len(x) for x in pedidos['items'])}
    # T1: elegir determinísticamente y rechazar duplicados con contenido conflictivo.
    for _, g in pedidos[pedidos.duplicated(['cliente_id','fecha'],keep=False)].groupby(['cliente_id','fecha']):
        contenido = g.drop(columns='pedido_id').to_dict('records')
        exigir(all(x == contenido[0] for x in contenido), 'Duplicado conflictivo')
    pedidos = pedidos.sort_values('pedido_id').drop_duplicates(['cliente_id','fecha']).copy()
    stats.update(duplicados=stats['pedidos_origen']-len(pedidos),pedidos_limpios=len(pedidos))
    # T2
    stats['variantes_region'] = int(clientes.region.nunique())
    clientes['region'] = clientes.region.str.strip().str.title()
    exigir(not clientes.region.isna().any() and clientes.region.nunique()==7,'Regiones inválidas')
    stats['regiones_normalizadas'] = int(clientes.region.nunique())
    # T3/T5: expandir para convertir cada precio individual.
    exigir(pedidos['items'].map(lambda x:isinstance(x,list) and len(x)>0 and all(isinstance(i,dict) for i in x)).all(),'Items inválidos')
    items = pedidos[['pedido_id','items']].explode('items',ignore_index=True)
    items = pd.concat([items[['pedido_id']],pd.json_normalize(items['items'])],axis=1)
    items['item_pos'] = items.groupby('pedido_id').cumcount()
    stats['precios_texto'] = int(items.precio_unitario.map(lambda x:isinstance(x,str)).sum())
    for col in ('cantidad','precio_unitario'):
        exigir(not items[col].map(lambda x:isinstance(x,bool)).any(), f'{col}: booleano inválido')
        items[col] = pd.to_numeric(items[col],errors='raise')
        exigir(items[col].map(math.isfinite).all(),f'{col}: no finito')
    exigir(((items.cantidad>0)&(items.cantidad%1==0)&(items.precio_unitario>=0)).all(),'Cantidad o precio inválido')
    items['monto'] = items.cantidad * items.precio_unitario
    exigir(items.monto.map(math.isfinite).all(),'Monto inválido')
    stats['items_desanidados'] = len(items)
    # T4
    pedidos['fecha'] = pd.to_datetime(pedidos.fecha,errors='raise')
    exigir(not pedidos.fecha.isna().any(),'Fecha de pedido inválida')
    pedidos['mes'] = pedidos.fecha.dt.strftime('%Y-%m')
    pedidos['campana'] = pedidos.campana.fillna('Sin campaña').replace(r'^\s*$','Sin campaña',regex=True)
    stats['fechas_convertidas'] = len(pedidos)
    # T5: uniones verificadas, sin pérdida ni multiplicación de filas.
    items = items.merge(productos[['producto_id','producto','categoria']],on='producto_id',how='left',validate='many_to_one')
    exigir(not items[['producto','categoria']].isna().any().any(),'Producto no encontrado')
    # T6
    totales = items.groupby('pedido_id',as_index=False).monto.sum().rename(columns={'monto':'total'})
    pedidos = pedidos.drop(columns='items').merge(totales,on='pedido_id',validate='one_to_one')
    pedidos = pedidos.merge(clientes[['cliente_id','cliente_nombre','region','fecha_registro']],on='cliente_id',how='left',validate='many_to_one')
    exigir(not pedidos[['cliente_nombre','region','fecha_registro']].isna().any().any(),'Cliente no encontrado')
    registro = pd.to_datetime(pedidos.fecha_registro,errors='raise')
    exigir(not registro.isna().any(),'Fecha de registro inválida')
    pedidos['completado'] = (pedidos.estado=='Completado').astype(int)
    pedidos['cliente_nuevo'] = (registro.dt.year==2025).astype(int)
    detalle = items.merge(pedidos[['pedido_id','mes','region','campana','estado']],on='pedido_id',validate='many_to_one')
    detalle = detalle[detalle.estado=='Completado'].copy()
    comp = pedidos[pedidos.completado==1]
    exigir(not comp.empty,'No hay pedidos completados')
    stats.update(pedidos_completados=len(comp),detalle_ventas=len(detalle))
    def records(df, campos, ids):
        registros = df[campos].to_dict('records')
        for r, id_ in zip(registros,ids):
            r['_id'] = id_
            for k,v in r.items():
                if isinstance(v,pd.Timestamp): r[k] = v.to_pydatetime()
                elif hasattr(v,'item'): r[k] = v.item()
                exigir(not pd.isna(r[k]), f'{id_}: campo {k} nulo')
        return registros
    salida = {'pedidos_limpios':records(pedidos,CAMPOS_PEDIDOS,pedidos.pedido_id),
              'detalle_ventas':records(detalle,CAMPOS_DETALLE,[f'{p}:{i}' for p,i in zip(detalle.pedido_id,detalle.item_pos)])}
    exigir(sum(x['monto'] for x in salida['detalle_ventas'])==sum(x['total'] for x in salida['pedidos_limpios'] if x['completado']), 'Totales no concilian')
    return salida, stats


def cargar_analitica(destino, salida):
    from bson import BSON
    from pymongo import ReplaceOne
    # Validar ambos conjuntos completos antes de alterar Atlas.
    for docs in salida.values():
        exigir(bool(docs) and len({r['_id'] for r in docs})==len(docs),'Salida vacía o IDs duplicados')
        for r in docs: BSON.encode(r)
    for nombre,docs in salida.items():
        col = destino[nombre]
        for i in range(0,len(docs),500):
            col.bulk_write([ReplaceOne({'_id':r['_id']},r,upsert=True) for r in docs[i:i+500]],ordered=True)
        # Retirar obsoletos SOLO después de completar los upserts.
        col.delete_many({'_id':{'$nin':[r['_id'] for r in docs]}})
        exigir(col.count_documents({})==len(docs), f'{nombre}: conteo incorrecto')
        print(f'{nombre}: {len(docs)} documentos')


def main():
    with get_client() as client:
        data = leer(client['mercabox'])
        fase = fase_origen(data)
        salida, stats = transformar(data)
        titulo(f'Transformaciones T1-T6: {fase}')
        for k,v in stats.items(): print(f'{k}: {v}')
        cargar_analitica(client['mercabox_analitica'],salida)
        print('ETL terminado. Ejecutar validar.py antes de usar Charts.')

if __name__=='__main__': main()
