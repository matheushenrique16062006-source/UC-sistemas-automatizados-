from dataclasses import dataclass
@dataclass
class Inputs:
 auto: bool=True
 emergency: bool=True
 source: bool=True
 a: bool=True
 b: bool=True
 start: bool=False
 reset: bool=False
 drain: bool=False
 enable: bool=True
class Tank:
 def __init__(self,level=10):
  self.level=level; self.alarm=False; self.restart=True; self.released=False; self.filling=False; self.prefer_b=False; self.a=False; self.b=False; self.scans=0; self.cycles=0; self.starts_a=0; self.starts_b=0
 def step(self,e):
  available=e.a or e.b
  if self.level>=95 or self.scans>=250 or not e.emergency or not e.source or not available: self.alarm=True
  if self.alarm or not e.auto or not e.enable: self.restart=True
  if e.reset and not e.start and e.emergency and e.source and available and self.level<80: self.alarm=False
  if not e.start: self.released=True
  if e.start and not e.reset and self.released and e.auto and e.enable and e.emergency and e.source and available and not self.alarm and self.level<80: self.restart=False
  if e.start: self.released=False
  run=e.enable and e.auto and e.emergency and e.source and available and not self.alarm and not self.restart and self.level<95
  was=self.filling
  if not run or self.level>=80: self.filling=False
  if run and self.level<=20: self.filling=True
  a=run and self.filling and e.a and (not self.prefer_b or not e.b)
  b=run and self.filling and e.b and (self.prefer_b or not e.a)
  self.starts_a+=int(a and not self.a); self.starts_b+=int(b and not self.b)
  self.a,self.b=a,b
  self.scans=self.scans+1 if self.filling else 0
  self.level=min(100,self.level+1.3*int(a or b))
  if was and not self.filling and self.level>=80: self.cycles+=1; self.prefer_b=not self.prefer_b
  if e.drain: self.level=max(0,self.level-.9)
  return self
