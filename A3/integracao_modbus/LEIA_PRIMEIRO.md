> **LADDER VISUAL v2.1:** para evitar conflito com uma versão antiga, execute `INICIAR_LADDER_VISUAL.bat` e abra **http://127.0.0.1:8877/#ladder-panel**. Seção com 44 redes abaixo dos comandos.

# A3 — Supervisório conectado por Modbus TCP

**Esta é uma versão adicional.** O simulador HTML original permanece no projeto em `A3/simulador/index.html` e funciona sozinho, sem instalações.

## Dois modos neste pacote

### A) CLP virtual local com comunicação Modbus TCP — pronto para testar

Requer **Python 3** no Windows. Não exige bibliotecas extras nem internet.

1. Descompacte o ZIP.
2. Entre na pasta `A3_integracao`.
3. Execute `INICIAR_LOCAL.bat` (ou `py -3 gateway.py --mode local`).
4. Abra `http://127.0.0.1:8765` no navegador.
5. Clique `Executar (modo local)` e `Partida (pulso)`; veja o nível subir.
6. Observe 80%, ative `Consumo`, aguarde 20%, observe alternância.
7. Desative a bomba em operação e veja a outra assumir; acione emergência e observe o alarme.
8. Para limpar alarme: corrija a falha, clique `Reset`, depois `Partida`.

**O que é real neste modo?** Existe um **servidor Modbus TCP efetivo** na porta **1502**, que responde a leituras e escritas de um cliente Modbus independente (FC03, FC06 e FC16). O CLP virtual é um processo Python baseado na lógica das 44 redes Ladder, não um CLP físico nem OpenPLC.

### B) Supervisório conectado ao runtime OpenPLC — requer instalação e validação

1. Instale o OpenPLC Editor e OpenPLC Runtime compatíveis com seu Windows.
2. Crie um novo programa **Structured Text (ST)**, copiando o conteúdo de `Tanque_A3_OpenPLC.st`. É uma portabilidade da lógica do arquivo `.rungs`, **não é importação do formato Rungs Studio**.
3. Configure uma tarefa cíclica perto de **200 ms** e associe esse programa à tarefa. Compile e carregue no runtime.
4. Habilite o **servidor Modbus TCP** e confira no seu runtime se os registros `%QW0..%QW31` estão expostos como **holding registers offsets 0..31**. **Mapeamentos variam entre OpenPLC v3/v4 e configurações**; não prossiga sem verificar os endereços usando um cliente Modbus.
5. Execute `INICIAR_OPENPLC.bat` ou `py -3 gateway.py --mode openplc --plc-host 127.0.0.1 --plc-port 502`.
6. Abra `http://127.0.0.1:8765` e veja `● OpenPLC externo · Modbus`. Se disser `Desconectado`, confira runtime, porta, firewall e mapa.
7. Clique Partida. O programa no OpenPLC, não o navegador, deverá atualizar as saídas lidas pelo supervisório.

**Importante:** essa integração OpenPLC não foi validada em um runtime Windows nesta entrega. É uma configuração e programa inicial de teste. Até compilar, executar e comprovar leitura/escrita dos registradores no seu PC, **não apresente como comprovadamente funcional**. Usar o arquivo `.rungs` no Rungs Studio continua sendo a demonstração original da lógica Ladder.

## Mapa de comunicação

`REGISTRADORES.csv` tem offsets Modbus **zero-based**. Holding registers 0 a 8 são comandos (0/1). Holding 20 a 31 são saídas. Nível usa inteiros: 100 = 10,0%; 800 = 80,0%. Modbus TCP não oferece criptografia nem autenticação; a demonstração usa localhost. Não exponha a porta na Internet.

## Teste de comunicação independente

Com `INICIAR_LOCAL.bat` aberto, execute em outro PowerShell:

```powershell
py -3 teste_modbus.py
```

O teste deve mostrar leituras Modbus, ligar a bomba A com comando de partida e verificar a emergência e o alarme. As mensagens automáticas de sucesso são produzidas apenas depois de confirmar os resultados.

## Limitações importantes

- Modo local executa uma transcrição Python da lógica das 44 redes, portanto **não é OpenPLC nem CLP físico**.
- Modo OpenPLC executa ST traduzido do Ladder `.rungs`: requer validação de equivalência e compatibilidade de endereços. Contadores INT de 16 bits podem transbordar em sessões longas.
- O modo OpenPLC não oferece controle de execução passo a passo (a velocidade depende da tarefa do CLP).
- O programa original Rungs Studio e a versão HTML independente são preservados como alternativa.
- O supervisório não possui autenticação: use somente em localhost ou laboratório isolado.

**Fontes de referência para conferir o mapeamento:** documentação do OpenPLC Runtime e guia de endereçamento do seu produto/versão. A interface trata endereços como offsets zero-based; alguns clientes mostram 40001 para offset zero.

## Visualização Ladder original

No supervisório integrado (`http://127.0.0.1:8765`), role até **Ladder original — 44 redes**. É possível filtrar redes, pesquisar tags e mostrar as instruções originais. A cor dos contatos é calculada a partir do estado atual disponível via gateway; não representa um monitor online dos estados por instrução do runtime OpenPLC. Para execução nativa, abra `A3/ladder/Controle_Tanque_Final.rungs` no Rungs Studio. O arquivo original também está acessível no link “Abrir arquivo .rungs original” dentro do supervisório.
