"""Teste externo do protocolo Modbus TCP do CLP virtual local, sem pacotes."""
import time, json, urllib.request
def http(action, **kwargs):
    urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8765/api/cmd", data=json.dumps(dict(action=action,**kwargs)).encode(),headers={"Content-Type":"application/json"}),timeout=2).read()
from gateway import ModbusClient
c=ModbusClient('127.0.0.1',1502)
a=c.read(0,32)
assert a[0:5]==[1,1,1,1,1],a[:5]
assert a[20]==100,a[20]
# Avança no ciclo e verifica acionamento
http("run",value=True)
time.sleep(.4)
c.write(5,1)
time.sleep(.6)
c.write(5,0)
time.sleep(.7)
a=c.read(0,32)
assert a[21]+a[22]==1,('Bombas não iniciaram',a[20:32])
assert a[20]>100,('Nível não subiu',a[20])
# Falha emergencial provoca alarme memorizado e paradas
c.write(1,0)
time.sleep(.5)
a=c.read(0,32)
assert a[23]==1 and a[21]==0 and a[22]==0,('Emergência inválida',a[20:32])
# Recuperação segura
c.write(1,1)
c.write(6,1)
time.sleep(.45)
c.write(6,0)
time.sleep(.4)
a=c.read(0,32)
assert a[23]==0,('Reset não limpou alarme',a[20:32])
print('OK — Modbus TCP FC03/FC06, partida, nível, emergência e reset verificados.')
