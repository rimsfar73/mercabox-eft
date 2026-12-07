"""CRUD verificable sobre mercabox; restaura el precio y elimina solo el cliente de prueba."""
from datetime import datetime
from conexion import get_client, titulo
from dataset import fase_origen, leer

CLIENTE={'_id':'cli_9001','nombre':'Camila Prueba CRUD','email':'camila.prueba@correo-ejemplo.com','region':'Metropolitana','fecha_registro':datetime.now().strftime('%Y-%m-%dT%H:%M:%S')}
PRODUCTO_ID='prod_1'

def ejecutar(db):
    fase=fase_origen(leer(db))
    original=db.productos.find_one({'_id':PRODUCTO_ID})
    precio=original['precio']; nuevo=44990 if precio!=44990 else precio+1
    creado=False; actualizado=False
    try:
        titulo('C - Crear cliente')
        r=db.clientes.insert_one(CLIENTE); creado=True; print(r.inserted_id,db.clientes.count_documents({}))
        titulo('R - Leer cliente')
        encontrado=db.clientes.find_one({'_id':CLIENTE['_id']}); print(encontrado)
        if encontrado!=CLIENTE: raise ValueError('Lectura CRUD incorrecta')
        titulo('U - Actualizar precio')
        r=db.productos.update_one({'_id':PRODUCTO_ID,'precio':precio},{'$set':{'precio':nuevo}})
        actualizado=r.modified_count==1
        print('antes:',precio,'después:',db.productos.find_one({'_id':PRODUCTO_ID})['precio'],'matched:',r.matched_count,'modified:',r.modified_count)
        if not actualizado: raise ValueError('No se modificó el producto')
        titulo('D - Eliminar cliente')
        r=db.clientes.delete_one({'_id':CLIENTE['_id']}); print('deleted:',r.deleted_count)
        if r.deleted_count!=1: raise ValueError('No se eliminó el cliente')
        creado=False
    finally:
        if actualizado:
            r=db.productos.update_one({'_id':PRODUCTO_ID,'precio':nuevo},{'$set':{'precio':precio}})
            if r.modified_count!=1: raise ValueError('No se pudo restaurar el precio; revisar manualmente')
            print('Precio original restaurado:',precio)
        if creado: db.clientes.delete_one({'_id':CLIENTE['_id']})
    if fase_origen(leer(db))!=fase: raise ValueError('Origen alterado')
    print('Origen verificado: CRUD sin cambios persistentes.')

if __name__=='__main__':
    with get_client() as client: ejecutar(client['mercabox'])
