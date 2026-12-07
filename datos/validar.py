"""Auditoría independiente (Python estándar) del anexo y del Atlas real."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from math import isclose
from dataset import cargar_json, nuevos_pedidos, leer, fase_origen, por_id
from conexion import get_client


def referencia(data):
    clientes = por_id(data['clientes']); productos = por_id(data['productos'])
    vistos = set(); pedidos = []; detalle = []; top = Counter()
    for p in sorted(data['pedidos'],key=lambda x:x['_id']):
        clave = p['cliente_id'],p['fecha']
        if clave in vistos: continue
        vistos.add(clave)
        c = clientes[p['cliente_id']]; fecha = datetime.fromisoformat(p['fecha'])
        region = c['region'].strip().title(); campana = p['campana'] or 'Sin campaña'
        total = 0; completado = int(p['estado']=='Completado')
        for i,item in enumerate(p['items']):
            prod = productos[item['producto_id']]; precio = float(item["precio_unitario"]); monto = item['cantidad']*precio; total += monto
            if completado:
                detalle.append(dict(_id=f"{p['_id']}:{i}",pedido_id=p['_id'],mes=fecha.strftime('%Y-%m'),region=region,campana=campana,producto=prod['nombre'],categoria=prod['categoria'],cantidad=item['cantidad'],precio_unitario=precio,monto=monto))
                top[prod['nombre']]+=monto
        pedidos.append(dict(_id=p['_id'],pedido_id=p['_id'],cliente_id=c['_id'],cliente_nombre=c['nombre'],region=region,fecha=fecha,mes=fecha.strftime('%Y-%m'),estado=p['estado'],campana=campana,total=total,completado=completado,cliente_nuevo=int(datetime.fromisoformat(c['fecha_registro']).year==2025)))
    return {'pedidos_limpios':pedidos,'detalle_ventas':detalle}


def resumen(salida):
    p=salida['pedidos_limpios']; d=salida['detalle_ventas']; comp=[x for x in p if x['completado']==1]
    ventas=sum(x['total'] for x in comp)
    k={'K1':ventas,'K2':ventas/len(comp),'K3':len(comp)/len(p)*100,'K4':sum(x['cliente_nuevo'] for x in p)/len(p)*100}
    r={'pedidos_limpios':len(p),'pedidos_completados':len(comp),'detalle_ventas':len(d),'kpis':k}
    for col in ('mes','categoria','region','campana','producto'):
        acum=Counter()
        for x in d: acum[x[col]]+=x['monto']
        r['ventas_por_'+col]=dict(sorted(acum.items(),key=lambda x:(-x[1],x[0])))
    acum=Counter()
    for x in comp: acum[(x['cliente_id'],x['cliente_nombre'],x['region'])]+=x['total']
    r['top_clientes']=[dict(cliente_id=i,cliente_nombre=n,region=g,total=v) for (i,n,g),v in sorted(acum.items(),key=lambda x:(-x[1],x[0]))[:10]]
    return r


def comparar(esperado, real):
    for n, docs in esperado.items():
        exp=por_id(docs); rec=por_id(real[n])
        if exp.keys()!=rec.keys(): raise ValueError(f'{n}: IDs diferentes')
        for id_,r in rec.items():
            if r!=exp[id_]: raise ValueError(f'{n}/{id_}: contenido diferente')
        print(f'{n}: {len(rec)} documentos verificados campo a campo')


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--local',action='store_true'); args=ap.parse_args()
    root=Path(__file__).resolve().parent.parent/'resultados'; root.mkdir(exist_ok=True)
    if args.local:
        data=cargar_json()
        for fase in ('antes','despues'):
            if fase=='despues': data['pedidos']+=nuevos_pedidos()
            r=resumen(referencia(data)); (root/f'esperado_{fase}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(fase,r['kpis'])
    else:
        with get_client() as client:
            data=leer(client['mercabox']); fase=fase_origen(data); esperado=referencia(data)
            real={n:list(client['mercabox_analitica'][n].find({})) for n in esperado}
            comparar(esperado,real); r=resumen(real)
            (root/f'atlas_{fase}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(fase,r['kpis'])

if __name__=='__main__': main()
