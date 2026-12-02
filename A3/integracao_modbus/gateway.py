#!/usr/bin/env python3
"""Gateway local para a A3. Modo 'local': CLP virtual Python + Modbus TCP.
Modo 'openplc': supervisório lê/escreve registradores em um OpenPLC externo.
Somente uso acadêmico em localhost/rede confiável. Sem autenticação.
"""
from __future__ import annotations
import argparse, json, socket, socketserver, struct, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

# Endereçamento Modbus zero-based (holding registers)
COMMANDS = {'Auto':0,'EmergencyOK':1,'SourceOK':2,'PumpA_OK':3,'PumpB_OK':4,
            'StartCmd':5,'Reset':6,'DrainCmd':7,'EnableIn':8}
STATES = {'Level_x10':20,'PumpA':21,'PumpB':22,'Alarm':23,'Filling':24,'PreferB':25,
          'Cycles':26,'StartsA':27,'StartsB':28,'FillScans':29,'RestartRequired':30,'ScanCount':31}
DEFAULTS = [1,1,1,1,1,0,0,0,1]

class Tank:
    """Transcrição sequencial das 44 redes de Controle_Tanque_Final.rungs (nível em décimos)."""
    def __init__(self):
        self.r=[0]*64;self.r[:9]=DEFAULTS
        self.level=100;self.alarm=False;self.restart=True;self.released=False
        self.filling=False;self.prefer_b=False;self.pump_a=False;self.pump_b=False
        self.was_filling=False;self.prev_a=False;self.prev_b=False
        self.scans=0;self.fill_scans=0;self.cycles=0;self.starts_a=0;self.starts_b=0
        self.export()
    def export(self):
        x=self.r
        vals=[self.level,self.pump_a,self.pump_b,self.alarm,self.filling,self.prefer_b,
              self.cycles,self.starts_a,self.starts_b,self.fill_scans,self.restart,self.scans]
        for j,v in enumerate(vals):x[20+j]=int(v)&65535
    def step(self):
        x=self.r; auto,emergency,source,ok_a,ok_b,start,reset,drain,enable=[bool(i) for i in x[:9]]
        available=ok_a or ok_b
        # Rungs 3-10: latches, interlocks
        if self.level>=950 or self.fill_scans>=250 or not emergency or not source or not available:self.alarm=True
        if self.alarm or not auto or not enable:self.restart=True
        if reset and not start and emergency and source and available and self.level<800:self.alarm=False
        if not start:self.released=True
        if start and not reset and self.released and auto and enable and emergency and source and available and not self.alarm and self.level<800:self.restart=False
        if start:self.released=False
        can=enable and auto and emergency and source and available and not self.alarm and not self.restart and self.level<950
        if not can or self.level>=800:self.filling=False
        if can and self.level<=200:self.filling=True
        a=can and self.filling and ok_a and (not self.prefer_b or not ok_b)
        b=can and self.filling and ok_b and (self.prefer_b or not ok_a)
        if a and not self.prev_a:self.starts_a+=1
        if b and not self.prev_b:self.starts_b+=1
        self.pump_a=a;self.pump_b=b;self.prev_a=a;self.prev_b=b
        if self.filling:self.fill_scans+=1
        else:self.fill_scans=0
        if a:self.level+=13
        if b:self.level+=13
        self.level=max(0,min(1000,self.level))
        high_edge=self.was_filling and not self.filling and self.level>=800
        if high_edge:self.cycles+=1;self.prefer_b=not self.prefer_b
        self.was_filling=self.filling
        if drain:self.level-=9
        self.level=max(0,self.level)
        self.scans+=1;self.export()
    def snapshot(self):
        return {'mode':'local','registers':list(self.r),'inputs':{k:bool(self.r[v]) for k,v in COMMANDS.items()},
                'tags':{'EnableIn':bool(self.r[8]),'EnableOut':bool(self.r[8]),
                        'PumpAvailable':bool(self.r[3] or self.r[4]),
                        'CanRun':bool(self.r[8] and self.r[0] and self.r[1] and self.r[2] and (self.r[3] or self.r[4]) and not self.alarm and not self.restart and self.level<950),
                        'ChosenA':bool(self.pump_a),'ChosenB':bool(self.pump_b),
                        'StartReleased':self.released,'PrevA':self.prev_a,'PrevB':self.prev_b,
                        'WasFilling':self.was_filling,'PrevPreferB':self.prefer_b,
                        'FillRate':1.3,'DrainRate':0.9},
                'outputs':{'Level':self.level/10,'PumpA':self.pump_a,'PumpB':self.pump_b,'Alarm':self.alarm,
                           'Filling':self.filling,'PreferB':self.prefer_b,'Cycles':self.cycles,'StartsA':self.starts_a,
                           'StartsB':self.starts_b,'FillScans':self.fill_scans,'RestartRequired':self.restart,'ScanCount':self.scans}}

def read_exact(sock,n):
    out=b''
    while len(out)<n:
        more=sock.recv(n-len(out))
        if not more:raise ConnectionError('Socket closed')
        out+=more
    return out

class ModbusClient:
    """Cliente mínimo Modbus TCP sem dependências para registros holding."""
    def __init__(self,host,port,unit=1):self.host=host;self.port=port;self.unit=unit;self.tid=0
    def call(self,pdu):
        self.tid=(self.tid+1)%65536
        with socket.create_connection((self.host,self.port),timeout=2) as sock:
            sock.settimeout(2)
            sock.sendall(struct.pack('>HHHB',self.tid,0,len(pdu)+1,self.unit)+pdu)
            h=read_exact(sock,7);tid,protocol,length,unit=struct.unpack('>HHHB',h)
            if tid!=self.tid or protocol!=0 or unit!=self.unit or length<2 or length>260:raise ValueError('MBAP inválido')
            resp=read_exact(sock,length-1)
            if resp[0]&0x80:raise ValueError(f'Modbus exception {resp[1]}')
            if resp[0]!=pdu[0]:raise ValueError('Código de função inesperado')
            return resp
    def read(self,addr,count):
        p=self.call(struct.pack('>BHH',3,addr,count))
        if p[1]!=count*2:raise ValueError('Tamanho incorreto')
        return list(struct.unpack('>'+'H'*count,p[2:]))
    def write(self,addr,value):self.call(struct.pack('>BHH',6,addr,value))

class App:
    def __init__(self,mode,host='127.0.0.1',port=502,interval=.18):
        self.mode=mode;self.lock=threading.RLock();self.plc=Tank();self.remote=ModbusClient(host,port)
        self.interval=interval;self.running=False;self.last_error=None
    def write(self,name,value):
        if name not in COMMANDS:raise ValueError('Comando desconhecido')
        address=COMMANDS[name];value=int(bool(value))
        with self.lock:
            if self.mode=='local':self.plc.r[address]=value
            else:self.remote.write(address,value)
    def read(self):
        with self.lock:
            if self.mode=='local':return self.plc.snapshot()
            regs=self.remote.read(0,32)
            return {'mode':'openplc','registers':regs,'inputs':{n:bool(regs[a]) for n,a in COMMANDS.items()},
                'outputs':{'Level':regs[20]/10,'PumpA':bool(regs[21]),'PumpB':bool(regs[22]),
                           'Alarm':bool(regs[23]),'Filling':bool(regs[24]),'PreferB':bool(regs[25]),
                           'Cycles':regs[26],'StartsA':regs[27],'StartsB':regs[28],
                           'FillScans':regs[29],'RestartRequired':bool(regs[30]),'ScanCount':regs[31]}}
    def tick(self):
        while True:
            time.sleep(self.interval)
            with self.lock:
                if self.running and self.mode=='local':self.plc.step()
    def reset(self):
        if self.mode!='local':raise ValueError('Reiniciar disponível somente no modo local')
        with self.lock:self.plc=Tank();self.running=False

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def respond(self,status,obj):
        b=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)))
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':
            b=(Path(__file__).parent/'supervisor_integrado.html').read_bytes()
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if self.path=='/ladder/original':
            b=(Path(__file__).parent.parent/'ladder'/'Controle_Tanque_Final.rungs').read_bytes()
            self.send_response(200);self.send_header('Content-Type','text/plain; charset=utf-8')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if self.path=='/api/state':
            try:self.respond(200,self.server.app.read()|{'running':self.server.app.running})
            except Exception as e:self.respond(503,{'error':str(e),'mode':self.server.app.mode})
            return
        self.respond(404,{'error':'not found'})
    def do_POST(self):
        if self.path!='/api/cmd':self.respond(404,{'error':'not found'});return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n<=0 or n>2048:raise ValueError('Tamanho inválido')
            obj=json.loads(self.rfile.read(n))
            app=self.server.app;action=obj.get('action')
            if action=='set':app.write(obj['name'],obj['value'])
            elif action=='pulse':
                name=obj['name']
                if name not in ('StartCmd','Reset'):raise ValueError('Pulso inválido')
                app.write(name,True)
                if app.mode=='local':
                    with app.lock:app.plc.step()
                else:time.sleep(.35) # PLC externo deve ter ciclo < 350ms
                app.write(name,False)
            elif action=='run':
                if app.mode!='local':raise ValueError('No OpenPLC o runtime define a execução')
                app.running=bool(obj['value'])
            elif action=='step':
                if app.mode!='local':raise ValueError('Step disponível somente no modo local')
                with app.lock:app.plc.step()
            elif action=='reset_local':app.reset()
            else:raise ValueError('Ação inválida')
            self.respond(200,{'ok':True})
        except Exception as e:self.respond(400,{'error':str(e)})

class ModbusHandler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(3)
        while True:
            try:
                h=read_exact(self.request,7);tid,proto,length,unit=struct.unpack('>HHHB',h)
                if proto!=0 or length<2 or length>260:return
                p=read_exact(self.request,length-1);fn=p[0];err=None
                with self.server.app.lock:
                    r=self.server.app.plc.r
                    if fn==3 and len(p)==5:
                        addr,count=struct.unpack('>HH',p[1:]);err=2 if addr+count>len(r) or count==0 or count>125 else None
                        if err is None:response=bytes([3,count*2])+struct.pack('>'+'H'*count,*r[addr:addr+count])
                    elif fn==6 and len(p)==5:
                        addr,value=struct.unpack('>HH',p[1:]);err=2 if addr not in COMMANDS.values() else None
                        if err is None:r[addr]=int(value!=0);response=p
                    elif fn==16 and len(p)>=6:
                        addr,count,bytecount=struct.unpack('>HHB',p[1:6]);err=3 if bytecount!=count*2 or len(p)!=6+bytecount or count<1 else None
                        if err is None and any(i not in COMMANDS.values() for i in range(addr,addr+count)):err=2
                        if err is None:
                            values=struct.unpack('>'+'H'*count,p[6:]);r[addr:addr+count]=[int(bool(v)) for v in values];response=struct.pack('>BHH',16,addr,count)
                    else:err=1
                if err is not None:response=bytes([fn|128,err])
                self.request.sendall(struct.pack('>HHHB',tid,0,len(response)+1,unit)+response)
            except (ConnectionError,TimeoutError,socket.timeout,OSError):return

class TCPServer(socketserver.ThreadingTCPServer):allow_reuse_address=True;daemon_threads=True

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=['local','openplc'],default='local')
    parser.add_argument('--http-port',type=int,default=8765)
    parser.add_argument('--modbus-port',type=int,default=1502,help='Servidor Modbus do CLP local, padrão 1502')
    parser.add_argument('--plc-host',default='127.0.0.1')
    parser.add_argument('--plc-port',type=int,default=502)
    parser.add_argument('--interval',type=float,default=.18)
    args=parser.parse_args();app=App(args.mode,args.plc_host,args.plc_port,args.interval)
    threading.Thread(target=app.tick,daemon=True).start()
    if args.mode=='local':
        modbus=TCPServer(('127.0.0.1',args.modbus_port),ModbusHandler);modbus.app=app
        threading.Thread(target=modbus.serve_forever,daemon=True).start()
        print(f'Modbus TCP local: 127.0.0.1:{args.modbus_port}')
    else:print(f'Cliente OpenPLC: {args.plc_host}:{args.plc_port} (sem servidor Modbus local)')
    http=ThreadingHTTPServer(('127.0.0.1',args.http_port),Handler);http.app=app
    print(f'Supervisório: http://127.0.0.1:{args.http_port}  |  modo={args.mode}')
    print('Ctrl+C para encerrar')
    try:http.serve_forever()
    except KeyboardInterrupt:pass
    finally:http.server_close()

if __name__=='__main__':main()
