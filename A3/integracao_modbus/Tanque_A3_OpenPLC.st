(* A3 - Reservatorio com duas bombas - adaptacao ST para OpenPLC
   Equivalente funcional proposto a Controle_Tanque_Final.rungs.
   REGISTROS %QW0..%QW31. Verifique mapa no runtime antes da demonstracao.
   TASK RECOMENDADA: 200 ms; FillScans conta VARREDURAS, nao segundos.
   Valores de nivel: decimos de porcento (100 = 10%; 800 = 80%).
   IMPORTANTE: o modelo ST e uma PORTABILIZACAO A VALIDAR no OpenPLC,
   nao um arquivo .rungs importavel diretamente.
*)
PROGRAM Tanque_A3
VAR
 Auto AT %QW0 : INT := 1;
 EmergencyOK AT %QW1 : INT := 1;
 SourceOK AT %QW2 : INT := 1;
 PumpA_OK AT %QW3 : INT := 1;
 PumpB_OK AT %QW4 : INT := 1;
 StartCmd AT %QW5 : INT := 0;
 ResetCmd AT %QW6 : INT := 0;
 DrainCmd AT %QW7 : INT := 0;
 EnableIn AT %QW8 : INT := 1;
 Level_x10 AT %QW20 : INT := 100;
 PumpA AT %QW21 : INT := 0;
 PumpB AT %QW22 : INT := 0;
 Alarm AT %QW23 : INT := 0;
 Filling AT %QW24 : INT := 0;
 PreferB AT %QW25 : INT := 0;
 Cycles AT %QW26 : INT := 0;
 StartsA AT %QW27 : INT := 0;
 StartsB AT %QW28 : INT := 0;
 FillScans AT %QW29 : INT := 0;
 RestartRequired AT %QW30 : INT := 1;
 ScanCount AT %QW31 : INT := 0;
END_VAR
VAR
 Available : BOOL;
 CanRun : BOOL;
 StartReleased : BOOL := FALSE;
 WasFilling : BOOL := FALSE;
 PrevA : BOOL := FALSE;
 PrevB : BOOL := FALSE;
 ASelected : BOOL;
 BSelected : BOOL;
 HighEdge : BOOL;
END_VAR

Available := (PumpA_OK <> 0) OR (PumpB_OK <> 0);
IF (Level_x10 >= 950) OR (FillScans >= 250) OR (EmergencyOK = 0)
   OR (SourceOK = 0) OR NOT Available THEN Alarm := 1; END_IF;
IF (Alarm <> 0) OR (Auto = 0) OR (EnableIn = 0) THEN RestartRequired := 1; END_IF;
IF (ResetCmd <> 0) AND (StartCmd = 0) AND (EmergencyOK <> 0) AND
   (SourceOK <> 0) AND Available AND (Level_x10 < 800) THEN Alarm := 0; END_IF;
IF StartCmd = 0 THEN StartReleased := TRUE; END_IF;
IF (StartCmd <> 0) AND (ResetCmd = 0) AND StartReleased AND (Auto <> 0)
   AND (EnableIn <> 0) AND (EmergencyOK <> 0) AND (SourceOK <> 0)
   AND Available AND (Alarm = 0) AND (Level_x10 < 800) THEN RestartRequired := 0; END_IF;
IF StartCmd <> 0 THEN StartReleased := FALSE; END_IF;

CanRun := (EnableIn <> 0) AND (Auto <> 0) AND (EmergencyOK <> 0)
          AND (SourceOK <> 0) AND Available AND (Alarm = 0)
          AND (RestartRequired = 0) AND (Level_x10 < 950);
IF (NOT CanRun) OR (Level_x10 >= 800) THEN Filling := 0; END_IF;
IF CanRun AND (Level_x10 <= 200) THEN Filling := 1; END_IF;

ASelected := (Filling <> 0) AND (PumpA_OK <> 0) AND
             ((PreferB = 0) OR (PumpB_OK = 0));
BSelected := (Filling <> 0) AND (PumpB_OK <> 0) AND
             ((PreferB <> 0) OR (PumpA_OK = 0));
IF CanRun AND ASelected AND NOT BSelected THEN PumpA := 1; ELSE PumpA := 0; END_IF;
IF CanRun AND BSelected AND NOT ASelected THEN PumpB := 1; ELSE PumpB := 0; END_IF;
IF (PumpA <> 0) AND NOT PrevA THEN StartsA := StartsA + 1; END_IF;
IF (PumpB <> 0) AND NOT PrevB THEN StartsB := StartsB + 1; END_IF;
PrevA := (PumpA <> 0); PrevB := (PumpB <> 0);
IF Filling <> 0 THEN FillScans := FillScans + 1; ELSE FillScans := 0; END_IF;
IF PumpA <> 0 THEN Level_x10 := Level_x10 + 13; END_IF;
IF PumpB <> 0 THEN Level_x10 := Level_x10 + 13; END_IF;
IF Level_x10 > 1000 THEN Level_x10 := 1000; END_IF;
IF Level_x10 < 0 THEN Level_x10 := 0; END_IF;
HighEdge := WasFilling AND (Filling = 0) AND (Level_x10 >= 800);
IF HighEdge THEN
 Cycles := Cycles + 1;
 IF PreferB = 0 THEN PreferB := 1; ELSE PreferB := 0; END_IF;
END_IF;
WasFilling := (Filling <> 0);
IF DrainCmd <> 0 THEN Level_x10 := Level_x10 - 9; END_IF;
IF Level_x10 < 0 THEN Level_x10 := 0; END_IF;
ScanCount := ScanCount + 1;
END_PROGRAM
