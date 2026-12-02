# A3 — Controle de reservatório com duas bombas

## Demonstração

- [Programa Ladder no Rungs Studio](https://studio.rungs.dev/zGzuG3AZ)
- [Simulador visual com Ladder](simulador/index.html): baixar e abrir no navegador.
- [IHM alternativa](simulador/IHM_Tanque_A3.html): baixar e abrir no navegador.
- [Relatório](documentacao/Relatorio_A3_Controle_Tanque.pdf)
- [Apresentação](apresentacao/Apresentacao_Final_A3_Reservatorio.pptx)

Os simuladores HTML executam um interpretador local da lógica Ladder; não são sincronizados com o Rungs Studio. A publicação pelo GitHub Pages ainda precisa ser habilitada.

## Documentação original

# A3 — Controle de tanque com duas bombas

Abra `ladder/Controle_Tanque_Final.rungs` no simulador e execute a matriz em `testes/`. A versão final ainda não foi compilada no CLP online. Os testes Python são auxiliares. O limite de 250 scans não é um TON. Preencha nomes e RAs no relatório e slides. Capturas históricas não validam a revisão.

Execute `python -m unittest discover -s testes -p "testes_*.py" -v` na raiz.


Atualização 25/11/2026: T06 aprovado no simulador (scan 53 → 54). Consulte o apêndice C e EV08/EV09. A afirmação anterior de ausência de validação deve ser lida como histórica. Demais cenários não foram reclassificados nesta revisão.


## Nova alternativa de demonstração: Modbus TCP

Veja [`integracao_modbus/LEIA_PRIMEIRO.md`](integracao_modbus/LEIA_PRIMEIRO.md).

- **Simulador HTML independente**: `simulador/index.html`, preservado e sem instalações.
- **CLP virtual Python com servidor Modbus TCP real**: execute `integracao_modbus/INICIAR_LOCAL.bat` (Python 3). Teste de protocolo local aprovado.
- **OpenPLC externo (experimental)**: `integracao_modbus/Tanque_A3_OpenPLC.st` + `INICIAR_OPENPLC.bat`. Requer compilação e testes no Windows; ainda não validado no OpenPLC.

O arquivo `.rungs` original está preservado em `ladder/`. Os dois simuladores não se conectam ao Rungs Studio em tempo real.

## Validação adicional em 01/12/2026

Os cenários T01–T05 e T07–T13 foram reproduzidos no **modelo Python com comunicação Modbus TCP**. Arquivos em `testes/VALIDACAO_MODBUS_PYTHON_2026-12-01.csv`, `testes/RESULTADOS_VALIDACAO_MODBUS_2026-12-01.txt` e `testes/LEIA_VALIDACAO_12_CENARIOS.md`. **Isso não substitui a validação do Ladder no Rungs Studio**: a matriz original continua com apenas T06 aprovado no site. T08 e T11 exigiram estímulos artificiais específicos, identificados no relatório de teste.
