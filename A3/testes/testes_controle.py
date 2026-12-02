import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulacao"))
from controle import Controle,Entradas
class Teste(unittest.TestCase):
 def inicio(self):
  c=Controle(); e=Entradas(); c.passo(e);e.start=True;c.passo(e);e.start=False;c.passo(e);return c,e
 def test_01_sem_partida_automatica(self):
  self.assertFalse(Controle().passo(Entradas())['A'])
 def test_02_bomba_a_primeiro_ciclo(self):
  c,e=self.inicio();self.assertTrue(c.passo(e)['A'])
 def test_03_selo_apos_minimo(self):
  c,e=self.inicio();e.minimo=True;self.assertTrue(c.passo(e)['A'])
 def test_04_maximo_desliga(self):
  c,e=self.inicio();e.minimo=e.maximo=True;self.assertFalse(c.passo(e)['A']);self.assertEqual(c.ciclos,1)
 def test_05_alternancia(self):
  c,e=self.inicio();e.minimo=e.maximo=True;c.passo(e);e.minimo=e.maximo=False;self.assertTrue(c.passo(e)['B'])
 def test_06_fallback_b(self):
  c,e=self.inicio();e.bomba_a_ok=False;self.assertTrue(c.passo(e)['B'])
 def test_07_ambas_indisponiveis(self):
  c,e=self.inicio();e.bomba_a_ok=e.bomba_b_ok=False;self.assertTrue(c.passo(e)['alarme'])
 def test_08_critico(self):
  c,e=self.inicio();e.minimo=e.maximo=e.critico=True;s=c.passo(e);self.assertTrue(s['alarme']);self.assertFalse(s['A'])
 def test_09_stop(self):
  c,e=self.inicio();e.stop_ok=False;self.assertFalse(c.passo(e)['A'])
 def test_10_emergencia(self):
  c,e=self.inicio();e.emergencia_ok=False;self.assertTrue(c.passo(e)['alarme'])
 def test_11_sensores_incoerentes(self):
  c,e=self.inicio();e.maximo=True;self.assertTrue(c.passo(e)['alarme'])
 def test_12_fonte_indisponivel(self):
  c,e=self.inicio();e.fonte_ok=False;self.assertTrue(c.passo(e)['alarme'])
 def test_13_timeout(self):
  c,e=self.inicio();self.assertTrue(c.passo(e,30)['alarme'])
 def test_14_reset_sem_repartida(self):
  c,e=self.inicio();e.emergencia_ok=False;c.passo(e);e.emergencia_ok=True;e.reset=True;s=c.passo(e);self.assertFalse(s['alarme']);self.assertFalse(s['auto'])
 def test_15_nao_reparte_com_start_seguro(self):
  c,e=self.inicio();e.emergencia_ok=False;c.passo(e);e.emergencia_ok=True;e.start=True;e.reset=True;self.assertTrue(c.passo(e)['alarme'])
 def test_16_nao_duas_bombas(self):
  c,e=self.inicio();s=c.passo(e);self.assertFalse(s['A'] and s['B'])
if __name__=='__main__':unittest.main(verbosity=2)
