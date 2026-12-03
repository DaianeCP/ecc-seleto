# Base de dados — planilha "Gestão de Imóveis"

Uma planilha no Google Drive, uma aba por assunto. O modelo vazio está em `assets/base-gestao-imoveis.xlsx` (cabeçalhos congelados e listas de opções nas colunas de tipo, status e situação). Ao criar a base, envie o arquivo para o Drive convertendo para Planilhas Google.

Códigos ligam as abas: `IM-001` (imóvel), `PR-001` (proprietário), `PE-001` (pessoa: inquilino, fiador, comprador), `CT-001` (contrato), `VD-001` (negociação de venda). Ao incluir um registro, use o próximo número livre da aba.

Datas em dd/mm/aaaa. Valores em número (sem "R$"), duas casas.

## Abas

**Imóveis**
Código · Endereço · Complemento · Bairro · Cidade/UF · CEP · Tipo (apto, casa, sala, loja, terreno) · Finalidade (locação, venda, ambos) · Área m² · Quartos · Vagas · Matrícula · Cartório · Inscrição IPTU · Condomínio (nome e contato do síndico/administradora) · Valor condomínio · Valor IPTU anual · Proprietário (PR-) · Status (disponível, alugado, à venda, vendido, indisponível) · Chaves (onde estão) · Observações

**Proprietários**
Código · Nome/Razão social · CPF/CNPJ · Estado civil e cônjuge · Telefone · E-mail · Endereço · Dados bancários / PIX para repasse · Taxa de administração % · Dia do repasse · Observações

**Pessoas**
Código · Nome · CPF/CNPJ · Papel (inquilino, fiador, comprador, interessado) · Telefone · E-mail · Endereço · Profissão · Renda declarada · Observações

**Contratos**
Código · Tipo (locação residencial, não residencial, temporada, administração) · Imóvel (IM-) · Proprietário (PR-) · Inquilino (PE-) · Garantia (caução, fiador, seguro-fiança, título de capitalização, sem garantia) · Garantidor/apólice · Início · Prazo (meses) · Fim · Valor inicial · Valor atual · Índice (IGP-M, IPCA, INPC, IVAR) · Último reajuste · Próximo reajuste · Dia de vencimento · Multa atraso % · Juros mês % · Multa rescisória (nº de aluguéis) · Encargos do inquilino (condomínio, IPTU, seguro incêndio) · Status (vigente, prorrogado indeterminado, em rescisão, encerrado) · Link do contrato assinado · Observações

**Lançamentos** — tudo o que entra ou sai, por contrato
Data · Contrato (CT-) · Competência (mm/aaaa) · Tipo (aluguel, condomínio, IPTU, multa, juros, reparo, taxa adm, outros) · Descrição · Valor previsto · Valor pago · Data pagamento · Situação (em aberto, pago, atrasado, acordo) · Responsável (inquilino, proprietário, imobiliária) · Observação (origem do valor)

**Repasses**
Competência · Contrato (CT-) · Proprietário (PR-) · Aluguel recebido · Encargos recebidos · Multa/juros recebidos · Taxa de administração · Despesas descontadas (descrição e valor) · Valor líquido · Data do repasse · Comprovante · Observações

**Vistorias**
Código · Contrato (CT-) · Tipo (entrada, saída, periódica) · Data · Vistoriador · Link do laudo · Link das fotos · Pendências · Situação

**Vendas** — pipeline de negociação
Código · Imóvel (IM-) · Proprietário (PR-) · Autorização (exclusiva/sem exclusividade, data, validade) · Valor pedido · Comissão % · Interessado (PE-) · Etapa (captação, anunciado, visita, proposta, sinal, documentação, escritura, registro, concluído, perdido) · Valor proposto · Valor fechado · Data da última ação · Próxima ação · Captador · Vendedor · Observações

**Agenda** — prazos que não podem passar
Data · Tipo (reajuste, fim de contrato, vencimento seguro, vistoria, renovatória, DIMOB, informe IR, visita, escritura) · Referência (CT-, IM-, VD-) · Descrição · Responsável · Feito (sim/não)

## Consultas frequentes

- **O que vence esta semana / este mês**: `Contratos.Próximo reajuste`, `Contratos.Fim`, `Agenda.Data` (não feito) dentro do período; `Lançamentos` com situação "em aberto" e vencimento passado.
- **Inadimplência**: `Lançamentos` tipo aluguel, situação "em aberto" ou "atrasado", agrupado por contrato, com dias de atraso.
- **Repasses pendentes**: aluguéis pagos na competência sem linha correspondente em `Repasses`.
- **Contratos comerciais na janela da renovatória**: tipo não residencial, fim entre 6 e 12 meses à frente.
