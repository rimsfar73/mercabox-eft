"""Adaptación segura del script oficial: carga inicial sin drop ni sobreescritura."""
from conexion import get_client
from dataset import cargar_json, leer, por_id


def cargar(db):
    data = cargar_json()
    actual = leer(db)
    # Preflight de todas las colecciones antes de escribir. Permite retomar una
    # carga parcial solo si cada documento existente coincide exactamente.
    for n, docs in actual.items():
        ref = por_id(data[n])
        if any(ref.get(r['_id']) != r for r in docs):
            raise ValueError(f'{n}: datos ajenos a carga inicial; no se modifica nada.')
    for n, docs in data.items():
        existentes = por_id(actual[n])
        faltantes = [r for r in docs if r['_id'] not in existentes]
        if faltantes:
            db[n].insert_many(faltantes)
        if por_id(list(db[n].find({}))) != por_id(docs):
            raise ValueError(f'{n}: verificación fallida')
        print(f'{n}: {len(docs)} documentos; nuevos: {len(faltantes)}')

if __name__ == '__main__':
    with get_client() as client:
        cargar(client['mercabox'])
