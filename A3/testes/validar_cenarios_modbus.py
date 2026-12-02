import sys, csv, json, time, threading, contextlib, socketserver
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'integracao_modbus'))
import gateway

class Suite:
 def __init__(self):
  self.app=gateway.App('local');self.server=gateway.TCPServer(('127.0.0.1',0),gateway.ModbusHandler);self.server.app=self.app
  self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
  self.cli=gateway.ModbusClient('127.0.0.1',self.server.server_address[1]);self.rows=[]
 def close(self): self.server.shutdown();self.server.server_close()
 def new(self):
  self.app.plc=gateway.Tank();self.app.running=False
 def set(self,k,v):self.cli.write(gateway.COMMANDS[k],int(v))
 def get(self):
  r=self.cli.read(0,32)
  return {'Level':r[20]/10,'PumpA':r[21],'PumpB':r[22],'Alarm':r[23],'Filling':r[24],'PreferB':r[25],'Cycles':r[26],'StartsA':r[27],'StartsB':r[28],'FillScans':r[29],'RestartRequired':r[30],'ScanCount':r[31]}
 def step(self,n=1):
  for _ in range(n):
   with self.app.lock:self.app.plc.step()
 def start(self):
  self.set('StartCmd',1);self.step();self.set('StartCmd',0);self.step()
 def drain_until(self,threshold=20,nmax=300):
  self.set('DrainCmd',1)
  for _ in range(nmax):
   if self.get()['Level']<=threshold:break
   self.step()
  self.set('DrainCmd',0)
 def record(self,id,desc,observed,ok,notes=''):
  self.rows.append({'ID':id,'Cenario':desc,'Ambiente':'CLP virtual Python via Modbus TCP (loopback)', 'Resultado': 'Aprovado neste ambiente' if ok else 'Falhou neste ambiente','Observacao':observed,'Limites':notes})
  print(f'{id}: {"PASS" if ok else "FAIL"} — {observed}')

s=Suite()
try:
 # T01
 s.new();s.step(5);before=s.get();s.start();after=s.get();ok=before['PumpA']==before['PumpB']==0 and after['PumpA']==1 and after['Filling']==1
 s.record('T01','Partida só com StartCmd',f"sem partida: A={before['PumpA']}, B={before['PumpB']}; após pulso: A={after['PumpA']}, B={after['PumpB']}, Filling={after['Filling']}, Level={after['Level']}",ok)
 # T02
 s.new();s.step();s.start();n=0
 while s.get()['Filling'] and n<200: s.step();n+=1
 r=s.get();s.record('T02','Parada em 80%',f"após {n} scans extras: Level={r['Level']}, A={r['PumpA']}, B={r['PumpB']}, Filling={r['Filling']}, Cycles={r['Cycles']}",r['Level']>=80 and not r['PumpA'] and not r['Filling'] and r['Cycles']==1)
 # T03
 s.new();s.step();s.start();
 while s.get()['Filling']:s.step()
 first=s.get();s.drain_until();s.step();second=s.get();
 # with restart not required, cycle starts automatically at <=20 (but if not, pulse)
 if not (second['PumpA'] or second['PumpB']):s.start();second=s.get()
 s.record('T03','Revezamento A/B',f"fim ciclo 1: PreferB={first['PreferB']}, Cycles={first['Cycles']}; no ciclo 2: A={second['PumpA']}, B={second['PumpB']}, Level={second['Level']}",first['PreferB']==1 and second['PumpB']==1 and second['PumpA']==0)
 # T04
 s.new();s.step();s.start();before=s.get();s.set('PumpA_OK',0);s.step();after=s.get();s.record('T04','Falha preferida A',f"antes A={before['PumpA']}; depois A={after['PumpA']}, B={after['PumpB']}, Alarm={after['Alarm']}",before['PumpA']==1 and after['PumpB']==1 and after['PumpA']==after['Alarm']==0)
 # T05
 s.new();s.step();s.start();s.set('PumpA_OK',0);s.set('PumpB_OK',0);s.step();r=s.get();s.record('T05','Duas bombas indisponíveis',f"A={r['PumpA']}, B={r['PumpB']}, Alarm={r['Alarm']}, Filling={r['Filling']}",r['Alarm']==1 and r['PumpA']==r['PumpB']==r['Filling']==0)
 # T07
 s.new();s.step();s.start();s.set('EmergencyOK',0);s.step();prior=s.get();s.set('EmergencyOK',1);s.set('Reset',1);s.step();s.set('Reset',0);s.step();after=s.get();s.start();started=s.get();s.record('T07','Reset sem partida',f"alarme antes={prior['Alarm']}; após reset: Alarm={after['Alarm']}, A={after['PumpA']}, RestartRequired={after['RestartRequired']}; após novo Start: A={started['PumpA']}",prior['Alarm']==1 and after['Alarm']==0 and after['PumpA']==after['PumpB']==0 and after['RestartRequired']==1 and started['PumpA']==1)
 # T08 force via test harness (NOT externally via Modbus, read-only)
 s.new();s.step();s.start();s.app.plc.level=950;s.app.plc.export();s.step();r=s.get();s.record('T08','Nível ≥95%',f"nível forçado em memória do modelo a 95%: Alarm={r['Alarm']}, A={r['PumpA']}, B={r['PumpB']}",r['Alarm']==1 and r['PumpA']==r['PumpB']==0,'Nível injetado diretamente no modelo de teste; não é escrita Modbus nem execução no Rungs Studio.')
 # T09
 s.new();s.step();s.start();s.set('SourceOK',0);s.step();r=s.get();s.record('T09','Fonte sem água',f"SourceOK=0: Alarm={r['Alarm']}, A={r['PumpA']}, B={r['PumpB']}",r['Alarm']==1 and r['PumpA']==r['PumpB']==0)
 # T10 across multi cycles
 s.new();s.step();s.start();both=0;steps=0
 for _ in range(3):
  while s.get()['Filling'] and steps<1100:
   r=s.get();both+=bool(r['PumpA'] and r['PumpB']);s.step();steps+=1
  s.drain_until();
  if not (s.get()['PumpA'] or s.get()['PumpB']): s.start()
 r=s.get();s.record('T10','Intertravamento',f"amostradas {steps} varreduras de enchimento em 3 ciclos; sobreposições A&B={both}",both==0 and steps>100,'Amostragem por varredura do modelo Python, não prova formal de todas as trajetórias possíveis.')
 # T11 use prototype altered fill rate by swapping original code in temporary loaded method
 import inspect
 base=inspect.getsource(gateway.Tank.step)
 import textwrap
 altered=textwrap.dedent(base).replace('self.level+=13','self.level+=2')
 namespace={};exec(altered,namespace)
 s.new();s.app.plc.step=namespace['step'].__get__(s.app.plc,gateway.Tank)
 s.step();s.start();
 for _ in range(270):
  if s.get()['Alarm']:break
  s.step()
 r=s.get();s.record('T11','250 scans com taxa alterada',f"modelo de teste alterado para ganho de 0,2 ponto percentual/scan: FillScans={r['FillScans']}, Alarm={r['Alarm']}, A={r['PumpA']}, Filling={r['Filling']}",r['Alarm']==1 and r['PumpA']==0 and r['Filling']==0,'Executado com modificação temporária na função step() do modelo de teste; não representa o pacote padrão e NÃO valida o Ladder.')
 # T12
 s.new();s.step();s.start();a=s.get()
 while s.get()['Filling']:s.step()
 first=s.get();s.drain_until();s.step()
 if not s.get()['PumpB']:s.start()
 b=s.get()
 while s.get()['Filling']:s.step()
 done=s.get();s.record('T12','Contadores',f"após início: StartsA={a['StartsA']}; ciclo1: Cycles={first['Cycles']}; ciclo2: StartsA={done['StartsA']}, StartsB={done['StartsB']}, Cycles={done['Cycles']}",a['StartsA']==1 and first['Cycles']==1 and done['StartsA']==1 and done['StartsB']==1 and done['Cycles']==2)
 # T13
 s.new();s.step();s.start();s.set('EmergencyOK',0);s.step();s.set('EmergencyOK',1);s.set('Reset',1);s.set('StartCmd',1);s.step();r=s.get();s.record('T13','Reset e Start simultâneos',f"Reset=1 StartCmd=1: Alarm={r['Alarm']}, RestartRequired={r['RestartRequired']}, PumpA={r['PumpA']}, PumpB={r['PumpB']}",r['Alarm']==1 and r['RestartRequired']==1 and r['PumpA']==r['PumpB']==0)
finally:s.close()
out=P/'testes'/'VALIDACAO_MODBUS_PYTHON_2026-12-01.csv'
with out.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=s.rows[0].keys(),delimiter=';');w.writeheader();w.writerows(s.rows)
summary=P/'testes'/'RESULTADOS_VALIDACAO_MODBUS_2026-12-01.txt'
passed=sum(r['Resultado']=='Aprovado neste ambiente' for r in s.rows)
summary.write_text(f'VALIDAÇÃO AUTOMATIZADA DO CLP VIRTUAL PYTHON + MODBUS TCP\nData: 2026-12-01\nCenários: {passed}/{len(s.rows)} aprovados no ambiente de teste.\n\nATENÇÃO: Estes resultados NÃO são execução/validação do programa .rungs no Rungs Studio.\nA matriz MATRIZ_VALIDACAO_CLP.csv original foi mantida sem alterações. T06 é o único marcado aprovado no Rungs Studio.\nT08 usa injeção de nível em memória do teste. T11 altera temporariamente a taxa no modelo de teste.\nT10 é observação por scans, não prova formal.\n\n'+ '\n'.join(f"{r['ID']}: {r['Resultado']} — {r['Observacao']}" for r in s.rows)+'\n',encoding='utf-8')
print('TOTAL:',passed,'/',len(s.rows));print('FILE:',out)
