"""Protótipo de lógica sequencial com tempo virtual; NÃO é um programa CLP."""
from dataclasses import dataclass

@dataclass
class Entradas:
    start: bool=False
    stop_ok: bool=True
    emergencia_ok: bool=True
    fonte_ok: bool=True
    minimo: bool=False
    maximo: bool=False
    critico: bool=False
    bomba_a_ok: bool=True
    bomba_b_ok: bool=True
    reset: bool=False

class Controle:
    def __init__(self):
        self.automatico=False; self.enchendo=False; self.preferida='A'
        self.ativa=None; self.falha=False; self.alarme=False; self.ciclos=0
        self.start_ant=False; self.reset_ant=False; self.tempo=0.0

    def passo(self,e:Entradas,dt=0.1):
        if dt<0: raise ValueError('dt negativo')
        partida=e.start and not self.start_ant
        reset=e.reset and not self.reset_ant
        self.start_ant=e.start; self.reset_ant=e.reset
        coerente=not ((e.maximo and not e.minimo) or (e.critico and not e.maximo))
        seguro=e.emergencia_ok and e.fonte_ok and coerente and not e.critico
        if not seguro: self.falha=True
        if self.falha:
            self.automatico=False; self.enchendo=False; self.ativa=None; self.tempo=0
        if reset and seguro and e.stop_ok and not e.start:
            self.falha=False; self.automatico=False; self.enchendo=False; self.ativa=None
        if not e.stop_ok:
            self.automatico=False; self.enchendo=False; self.ativa=None; self.tempo=0
        elif partida and seguro and not self.falha:
            self.automatico=True
        if self.automatico and seguro and not self.falha:
            if e.maximo:
                if self.enchendo:
                    self.ciclos+=1
                    self.preferida='B' if self.ativa=='A' else 'A'
                self.enchendo=False; self.ativa=None; self.tempo=0
            elif not e.minimo and not self.enchendo:
                self.enchendo=True
            if self.enchendo:
                disponibilidade={'A':e.bomba_a_ok,'B':e.bomba_b_ok}
                if self.ativa is None or not disponibilidade[self.ativa]:
                    outra='B' if self.preferida=='A' else 'A'
                    if disponibilidade[self.preferida]: self.ativa=self.preferida
                    elif disponibilidade[outra]: self.ativa=outra
                    else: self.falha=True; self.ativa=None
                if not self.falha:
                    self.tempo+=dt
                    if self.tempo>=30: self.falha=True; self.ativa=None
        if self.falha:
            self.automatico=False; self.enchendo=False; self.ativa=None
        self.alarme=self.falha
        return {'A':self.ativa=='A','B':self.ativa=='B','alarme':self.alarme,
                'auto':self.automatico,'ciclos':self.ciclos,'preferida':self.preferida}
