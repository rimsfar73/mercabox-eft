"""Funciones comunes para archivos oficiales y prueba de actualización."""
import json
from pathlib import Path

NOMBRES = ('clientes', 'productos', 'pedidos')

def cargar_json():
    return {n: json.loads((Path(__file__).parent / f'{n}.json').read_text(encoding='utf-8')) for n in NOMBRES}


def nuevos_pedidos():
    # Payload idéntico al script oficial agregar_pedidos.py.
    return [{'_id': f'ped_nuevo_{i}', 'cliente_id': f'cli_{i * 7}',
             'fecha': f'2025-06-{20 + (i % 10):02d}T19:30:00',
             'estado': 'Completado', 'campana': None,
             'items': [{'producto_id': 'prod_12', 'cantidad': 1, 'precio_unitario': 158380}]}
            for i in range(1, 11)]


def por_id(registros):
    d = {r['_id']: r for r in registros}
    if len(d) != len(registros):
        raise ValueError('IDs duplicados')
    return d


def leer(db):
    return {n: list(db[n].find({})) for n in NOMBRES}


def fase_origen(data):
    base = cargar_json()
    for n in ('clientes', 'productos'):
        if por_id(data[n]) != por_id(base[n]):
            raise ValueError(f'{n}: difiere del anexo oficial; revisar CRUD u otra modificación.')
    real = por_id(data['pedidos'])
    inicial = por_id(base['pedidos'])
    final = por_id(base['pedidos'] + nuevos_pedidos())
    if real == inicial:
        return 'antes'
    if real == final:
        return 'despues'
    raise ValueError('pedidos: no corresponde al anexo ni a la actualización oficial completa.')
