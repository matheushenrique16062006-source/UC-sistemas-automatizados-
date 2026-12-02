import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'simulacao'))
from modelo_varredura import Tank,Inputs
class TestScan(unittest.TestCase):
 def start(self):
  t=Tank(); e=Inputs(); t.step(e); e.start=True;t.step(e);e.start=False;return t,e
 def test_start(self):
  t=Tank();t.step(Inputs());self.assertFalse(t.a);t,e=self.start();self.assertTrue(t.a)
 def test_cycle(self):
  t,e=self.start()
  for _ in range(70):t.step(e)
  self.assertEqual(t.cycles,1);self.assertFalse(t.a);self.assertTrue(t.prefer_b)
  e.drain=True
  for _ in range(75):t.step(e)
  self.assertTrue(t.b);self.assertEqual(t.starts_b,1)
 def test_failover(self):
  t,e=self.start();e.a=False;t.step(e);self.assertTrue(t.b);self.assertFalse(t.a)
 def test_both(self):
  t,e=self.start();e.a=e.b=False;t.step(e);self.assertTrue(t.alarm);self.assertFalse(t.a or t.b)
 def test_emergency(self):
  t,e=self.start();e.emergency=False;t.step(e);self.assertTrue(t.alarm);self.assertFalse(t.a or t.b)
 def test_reset(self):
  t,e=self.start();e.emergency=False;t.step(e);e.emergency=True;e.reset=True;e.start=True;t.step(e);self.assertTrue(t.alarm);e.start=False;t.step(e);self.assertFalse(t.alarm);self.assertFalse(t.a);e.reset=False;e.start=True;t.step(e);self.assertTrue(t.a)
 def test_high(self):
  t=Tank(96);t.step(Inputs());self.assertTrue(t.alarm)
 def test_source(self):
  t,e=self.start();e.source=False;t.step(e);self.assertTrue(t.alarm);self.assertFalse(t.a or t.b)
 def test_timeout(self):
  t,e=self.start();t.scans=250;t.step(e);self.assertTrue(t.alarm);self.assertFalse(t.a or t.b)
 def test_exclusion(self):
  t,e=self.start()
  for i in range(300):
   e.drain=i%100<70;t.step(e);self.assertFalse(t.a and t.b)
