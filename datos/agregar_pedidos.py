"""Actualización oficial de diez pedidos. Sin duplicar ni sobrescribir datos ajenos."""
from conexion import get_client
from dataset import cargar_json, nuevos_pedidos, leer, por_id, fase_origen


def agregar(db):
    base = cargar_json()
    actual = leer(db)
    for n in ('clientes', 'productos'):
        if por_id(actual[n]) != por_id(base[n]):
            raise ValueError(f'{n}: origen alterado')
    inicial = por_id(base['pedidos'])
    nuevos = por_id(nuevos_pedidos())
    real = por_id(actual['pedidos'])
    if any(real.get(k) != v for k,v in inicial.items()) or any(({**inicial, **nuevos}).get(k) != v for k,v in real.items()):
        raise ValueError('Origen incompatible con la prueba oficial.')
    faltantes = [v for k,v in nuevos.items() if k not in real]
    if faltantes:
        db.pedidos.insert_many(faltantes)
    if fase_origen(leer(db)) != 'despues':
        raise ValueError('Prueba incompleta')
    print(f'Pedidos nuevos insertados: {len(faltantes)}; pedidos: {db.pedidos.count_documents({})}')

if __name__ == '__main__':
    with get_client() as client:
        agregar(client['mercabox'])
