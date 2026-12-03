# Cálculos

Todos os cálculos estão em `scripts/calculos.py`. Rode o script e use a memória de cálculo que ele imprime; ela vai junto do documento para o cliente. Arredondamento: duas casas, meio para cima (padrão bancário brasileiro), aplicado só no resultado final de cada etapa.

## Reajuste anual

Índice acumulado de 12 meses = produto de (1 + variação mensal) − 1.

```
novo aluguel = aluguel atual × (1 + acumulado)
```

- Período: os 12 meses anteriores ao mês do aniversário do contrato (ex.: aniversário em dezembro → índices de dezembro do ano anterior a novembro; se o índice do último mês ainda não saiu, use até o mês anterior e diga isso na carta — é a prática do mercado).
- Fonte: Banco Central (SGS) — IGP-M série 189, IPCA série 433, INPC série 188. `python3 scripts/calculos.py indice --serie igpm --ate 2026-10` busca e soma os 12 meses.
- Acumulado negativo: siga o contrato. Se ele for omisso, não aplique redução por conta própria; avise a corretora para decidir com o proprietário.
- Envie a carta de reajuste com antecedência (30 dias é uma boa prática) e atualize `Contratos.Valor atual` e `Contratos.Próximo reajuste` na base.

## Atraso

```
multa = valor × multa%                          (uma vez)
juros = valor × juros% ao mês × dias de atraso / 30   (pro rata die, simples)
correção = valor × variação do índice no período (opcional, quando houver)
total = valor + multa + juros + correção
```

- Dias de atraso contam do dia seguinte ao vencimento até o dia do pagamento.
- Se o vencimento cair em fim de semana ou feriado, o pagamento no próximo dia útil não é atraso — o script avisa quando o vencimento cai em sábado ou domingo; feriados, confira manualmente.
- Multa e juros sobre o aluguel e encargos vencidos; não cobre multa sobre multa.
- Desconto de pontualidade (bonificação), se existir no contrato, é perdido no atraso — inclua no valor base.

## Multa rescisória proporcional (Lei 8.245, art. 4º)

```
multa devida = multa total × (meses que faltam / prazo total em meses)
```

Ex.: multa de 3 aluguéis (R$ 7.500), contrato de 30 meses, 12 cumpridos → 7.500 × 18/30 = R$ 4.500,00. Dispensada em transferência de emprego com aviso de 30 dias.

## Aluguel proporcional (pró-rata)

```
proporcional = aluguel mensal / dias do mês × dias de uso
```

Use os dias reais do mês (28, 29, 30 ou 31). Alguns contratos usam mês comercial de 30 dias — siga o contrato e informe a convenção usada (`--base 30`).

## Repasse ao proprietário

```
taxa de administração = valor recebido do aluguel × taxa%
repasse = valor recebido − taxa de administração − despesas por conta do proprietário
```

- Taxa de administração incide sobre o **aluguel efetivamente recebido** (não sobre condomínio e IPTU que só transitam). Se o contrato de administração disser diferente, siga-o.
- Multa e juros recebidos por atraso: seguem o contrato de administração (em geral repassados ao proprietário).
- Primeiro aluguel: muitas imobiliárias retêm como taxa de intermediação (locação) — confira o contrato de administração.
- Registre cada repasse em `Repasses`: competência, recebido, taxa, despesas discriminadas, líquido, data do repasse.

## Comissão de venda

```
comissão = valor da venda × percentual
```

Divisão entre captador, vendedor e imobiliária conforme combinado (`--divisao 50:Captador 50:Vendedor`). Percentual de referência: as tabelas dos CRECI regionais (em geral 6% a 8% para urbano) são sugestão, não obrigação — use o combinado na autorização de venda.

## Informe anual ao proprietário

Some, por proprietário e por imóvel, os lançamentos do ano em `Repasses`: aluguel bruto recebido, taxa de administração, despesas dedutíveis pagas pelo locador (IPTU, condomínio), líquido repassado, mês a mês. Indique se o inquilino é PF (carnê-leão) ou PJ (IR retido na fonte, com CNPJ da fonte pagadora).
