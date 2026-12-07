"""Sin Atlas: comprobar transformación, equivalencia y repetibilidad."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'datos'))
from dataset import cargar_json, nuevos_pedidos, fase_origen
from etl import transformar
from validar import referencia, comparar, resumen

class TestETL(unittest.TestCase):
    def setUp(self): self.data=cargar_json()
    def comprobar(self,data, fase, n, detalle, ventas):
        self.assertEqual(fase_origen(data),fase)
        salida,stats=transformar(data)
        comparar(referencia(data),salida)
        self.assertEqual(stats['pedidos_limpios'],n)
        self.assertEqual(stats['detalle_ventas'],detalle)
        self.assertEqual(stats['duplicados'],25)
        self.assertEqual(stats['regiones_normalizadas'],7)
        self.assertEqual(stats['variantes_region'],17)
        self.assertEqual(stats['precios_texto'],270)
        self.assertEqual(resumen(salida)['kpis']['K1'],ventas)
        return salida
    def test_antes(self): self.comprobar(self.data,'antes',1500,2103,117482100)
    def test_despues(self):
        self.data['pedidos']+=nuevos_pedidos(); self.comprobar(self.data,'despues',1510,2113,119065900)
    def test_repetibilidad(self):
        a,_=transformar(self.data)
        self.data['pedidos'].reverse(); b,_=transformar(self.data)
        comparar(a,b)
    def test_rechazo_precio(self):
        self.data['pedidos'][0]['items'][0]['precio_unitario']='incorrecto'
        with self.assertRaises(ValueError): transformar(self.data)
    def test_rechazo_producto(self):
        self.data['productos']=self.data['productos'][1:]
        with self.assertRaises(ValueError): transformar(self.data)
    def test_origen_alterado(self):
        self.data['productos'][0]['precio']+=1
        with self.assertRaises(ValueError): fase_origen(self.data)
    def test_rechazo_cliente(self):
        self.data['clientes']=self.data['clientes'][1:]
        with self.assertRaises(ValueError): transformar(self.data)

if __name__=='__main__': unittest.main()
