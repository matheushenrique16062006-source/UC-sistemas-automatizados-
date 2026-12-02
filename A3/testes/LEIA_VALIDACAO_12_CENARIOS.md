# Execução complementar dos cenários T01–T13 (exceto T06)

Executada em 01/12/2026 com `python testes/validar_cenarios_modbus.py` a partir de qualquer diretório, utilizando o **CLP virtual em Python** de `integracao_modbus/gateway.py` e cliente **Modbus TCP de verdade** em loopback, com varreduras acionadas pelo próprio teste para garantir reprodutibilidade.

**Resultado deste ambiente: 12/12 cenários satisfizeram as expectativas observadas.** Esse número **não se refere ao arquivo `.rungs` sendo executado no Rungs Studio**. A matriz `MATRIZ_VALIDACAO_CLP.csv` continua com apenas T06 aprovado no simulador online; não altere seus estados sem executar e registrar os testes no site.

- **10 cenários sem ajustes de lógica**: T01, T02, T03, T04, T05, T07, T09, T10, T12 e T13.
- **T08**: a variável de nível é apenas leitura no mapa Modbus. Para testar `Level >= 95` houve injeção de `Level=95.0` diretamente na memória do modelo no ensaio. Não é alteração por comando da interface.
- **T11**: o código padrão usa `+1.3` por scan de bomba e `-0.9` por scan com consumo, por isso o enchimento termina antes de 250 scans. Para forçar o caso, a função `step` foi **substituída apenas durante o teste**, com taxa de `+0.2` por scan. Isso valida o tratamento do contador no modelo de teste modificado, não uma prova do Ladder original. Durante o teste, `FillScans` retorna a zero depois do alarme, pois o enchimento termina; por isso a evidência mostra `Alarm=1` e `Filling=0`.
- **T10**: verificação por amostragem de varreduras em três ciclos; não prova exaustivamente todas as situações.

A coluna `Ambiente` do CSV de resultados identifica exatamente o que foi executado. A comprovação do Ladder original depende de rodar e evidenciar cada caso no Rungs Studio.

Para reproduzir: `cd A3` e `python testes/validar_cenarios_modbus.py`. Use Python 3.9+ e nenhuma dependência adicional.
