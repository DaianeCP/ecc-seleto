#!/usr/bin/env python3
"""Cálculos de administração de imóveis (locação e venda).

Cada subcomando imprime uma memória de cálculo em português, pronta para
colar em recibo, carta ou extrato. Valores em reais, arredondados ao centavo
(meio para cima) no resultado de cada etapa.

Subcomandos: reajuste, indice, atraso, rescisao, prorata, repasse, comissao.
Use --help em cada um para ver as opções.
"""

import argparse
import calendar
import json
import sys
import urllib.request
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
SERIES_BCB = {"igpm": 189, "ipca": 433, "inpc": 188}
NOMES_SERIE = {"igpm": "IGP-M (FGV)", "ipca": "IPCA (IBGE)", "inpc": "INPC (IBGE)"}


def d(valor):
    return Decimal(str(valor))


def r(valor):
    return d(valor).quantize(CENT, rounding=ROUND_HALF_UP)


def brl(valor):
    texto = f"{r(valor):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(valor, casas=4):
    texto = f"{d(valor):.{casas}f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",") + "%"


def data(texto):
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError(f"data inválida: {texto} (use aaaa-mm-dd ou dd/mm/aaaa)")


def fmt_data(dt):
    return dt.strftime("%d/%m/%Y")


def acumular(variacoes_pct):
    fator = Decimal(1)
    for v in variacoes_pct:
        fator *= 1 + d(v) / 100
    return (fator - 1) * 100


# --- reajuste -------------------------------------------------------------

def cmd_reajuste(a):
    if a.acumulado is None and not a.indices:
        sys.exit("Informe --acumulado ou --indices (12 variações mensais).")
    linhas = []
    if a.indices:
        if len(a.indices) != 12:
            linhas.append(f"ATENÇÃO: {len(a.indices)} variações informadas; o reajuste anual usa 12.")
        acumulado = acumular(a.indices)
        linhas.append("Variações mensais: " + "; ".join(pct(v) for v in a.indices))
        linhas.append("Acumulado = produto de (1 + variação) − 1 = " + pct(acumulado))
    else:
        acumulado = d(a.acumulado)
        linhas.append("Índice acumulado informado: " + pct(acumulado))
    novo = r(d(a.valor) * (1 + acumulado / 100))
    diferenca = novo - r(a.valor)
    print("REAJUSTE ANUAL")
    for linha in linhas:
        print(linha)
    print(f"Aluguel atual: {brl(a.valor)}")
    print(f"Novo aluguel: {brl(a.valor)} × (1 + {pct(acumulado)}) = {brl(novo)}")
    print(f"Diferença: {brl(diferenca)}")
    if acumulado < 0:
        print("ATENÇÃO: índice negativo. Siga o contrato; se omisso, decida com o proprietário antes de reduzir.")


# --- índice (Banco Central, SGS) -----------------------------------------

def buscar_serie(serie, ate_ano, ate_mes):
    fim_mes = ate_mes
    ini_ano, ini_mes = (ate_ano - 1, ate_mes + 1) if ate_mes < 12 else (ate_ano, 1)
    inicio = f"01/{ini_mes:02d}/{ini_ano}"
    fim = f"{calendar.monthrange(ate_ano, fim_mes)[1]:02d}/{fim_mes:02d}/{ate_ano}"
    url = (f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{SERIES_BCB[serie]}/dados"
           f"?formato=json&dataInicial={inicio}&dataFinal={fim}")
    with urllib.request.urlopen(url, timeout=20) as resp:
        dados = json.load(resp)
    return [(item["data"][3:], item["valor"]) for item in dados], url


def cmd_indice(a):
    ano, mes = (int(x) for x in a.ate.split("-"))
    try:
        meses, url = buscar_serie(a.serie, ano, mes)
    except Exception as erro:  # sem internet ou API fora do ar
        sys.exit(f"Não foi possível consultar o Banco Central ({erro}). "
                 "Peça ao usuário o acumulado de 12 meses (FGV para IGP-M, IBGE para IPCA/INPC).")
    print(f"ÍNDICE {NOMES_SERIE[a.serie]} — 12 meses até {mes:02d}/{ano}")
    for competencia, valor in meses:
        print(f"  {competencia}: {valor.replace('.', ',')}%")
    if len(meses) != 12:
        print(f"ATENÇÃO: a série retornou {len(meses)} meses; o último índice pode não ter saído ainda.")
    acumulado = acumular(v for _, v in meses)
    print(f"Acumulado: {pct(acumulado)}")
    print(f"Fonte: Banco Central do Brasil, SGS série {SERIES_BCB[a.serie]} — {url}")
    if a.valor:
        novo = r(d(a.valor) * (1 + acumulado / 100))
        print(f"Novo aluguel: {brl(a.valor)} × (1 + {pct(acumulado)}) = {brl(novo)}")


# --- atraso ---------------------------------------------------------------

def cmd_atraso(a):
    valor = d(a.valor)
    dias = (a.pagamento - a.vencimento).days
    print("ATRASO DE PAGAMENTO")
    print(f"Valor em atraso: {brl(valor)} · vencimento {fmt_data(a.vencimento)} · pagamento {fmt_data(a.pagamento)}")
    if a.vencimento.weekday() >= 5:
        print("ATENÇÃO: o vencimento caiu em fim de semana; pagamento no próximo dia útil não é atraso.")
    if dias <= 0:
        print("Sem atraso: nada a acrescer.")
        return
    multa = r(valor * d(a.multa) / 100)
    juros = r(valor * d(a.juros_mes) / 100 * dias / 30)
    correcao = r(valor * d(a.correcao) / 100) if a.correcao else Decimal(0)
    total = r(valor + multa + juros + correcao)
    print(f"Dias de atraso: {dias}")
    print(f"Multa: {brl(valor)} × {pct(a.multa)} = {brl(multa)}")
    print(f"Juros: {brl(valor)} × {pct(a.juros_mes)} ao mês × {dias}/30 dias = {brl(juros)}")
    if a.correcao:
        print(f"Correção monetária: {brl(valor)} × {pct(a.correcao)} = {brl(correcao)}")
    print(f"Total a pagar: {brl(total)}")


# --- multa rescisória -----------------------------------------------------

def cmd_rescisao(a):
    if a.multa_total is None:
        if a.aluguel is None:
            sys.exit("Informe --multa-total ou --aluguel com --n-alugueis.")
        multa_total = r(d(a.aluguel) * a.n_alugueis)
        base = f"{a.n_alugueis} aluguéis de {brl(a.aluguel)} = {brl(multa_total)}"
    else:
        multa_total = r(a.multa_total)
        base = brl(multa_total)
    restantes = a.prazo_meses - a.cumpridos
    print("MULTA RESCISÓRIA PROPORCIONAL (Lei 8.245/91, art. 4º)")
    print(f"Multa contratual: {base}")
    print(f"Prazo: {a.prazo_meses} meses · cumpridos: {a.cumpridos} · restantes: {max(restantes, 0)}")
    if restantes <= 0:
        print("Prazo cumprido: multa não devida.")
        return
    devida = r(multa_total * restantes / a.prazo_meses)
    print(f"Multa devida: {brl(multa_total)} × {restantes}/{a.prazo_meses} = {brl(devida)}")
    print("Dispensada se a saída decorrer de transferência de emprego, com aviso de 30 dias (parágrafo único).")


# --- pró-rata ------------------------------------------------------------

def cmd_prorata(a):
    if a.fim < a.inicio:
        sys.exit("A data final é anterior à inicial.")
    if (a.inicio.year, a.inicio.month) != (a.fim.year, a.fim.month):
        sys.exit("Calcule um mês por vez (início e fim no mesmo mês).")
    dias_uso = (a.fim - a.inicio).days + 1
    dias_mes = a.base or calendar.monthrange(a.inicio.year, a.inicio.month)[1]
    valor = r(d(a.valor) / dias_mes * dias_uso)
    convencao = "mês comercial de 30 dias" if a.base else f"dias reais do mês ({dias_mes})"
    print("ALUGUEL PROPORCIONAL")
    print(f"Período: {fmt_data(a.inicio)} a {fmt_data(a.fim)} = {dias_uso} dias · convenção: {convencao}")
    print(f"Valor: {brl(a.valor)} ÷ {dias_mes} × {dias_uso} = {brl(valor)}")


# --- repasse --------------------------------------------------------------

def parse_itens(itens):
    resultado = []
    for item in itens or []:
        valor, _, descricao = item.partition(":")
        resultado.append((d(valor.replace(",", ".")), descricao or "sem descrição"))
    return resultado


def cmd_repasse(a):
    aluguel = d(a.aluguel)
    encargos = d(a.encargos or 0)
    acrescimos = d(a.acrescimos or 0)
    recebido = aluguel + encargos + acrescimos
    taxa = r(aluguel * d(a.taxa_adm) / 100)
    despesas = parse_itens(a.despesas)
    total_despesas = r(sum((v for v, _ in despesas), Decimal(0)))
    liquido = r(recebido - taxa - total_despesas)
    print("REPASSE AO PROPRIETÁRIO")
    print(f"Aluguel recebido: {brl(aluguel)}")
    if encargos:
        print(f"Encargos recebidos para repasse (condomínio, IPTU etc.): {brl(encargos)}")
    if acrescimos:
        print(f"Multa e juros recebidos: {brl(acrescimos)}")
    print(f"Total recebido: {brl(recebido)}")
    print(f"Taxa de administração: {brl(aluguel)} × {pct(a.taxa_adm)} = {brl(taxa)} (sobre o aluguel)")
    for valor, descricao in despesas:
        print(f"Despesa: {descricao} = {brl(valor)}")
    if despesas:
        print(f"Total de despesas: {brl(total_despesas)}")
    print(f"Valor líquido a repassar: {brl(liquido)}")
    if liquido < 0:
        print("ATENÇÃO: saldo negativo; combine com o proprietário o reembolso ou o desconto no próximo repasse.")


# --- comissão ------------------------------------------------------------

def cmd_comissao(a):
    total = r(d(a.valor_venda) * d(a.percentual) / 100)
    print("COMISSÃO DE VENDA")
    print(f"Valor da venda: {brl(a.valor_venda)} × {pct(a.percentual)} = {brl(total)}")
    partes = parse_itens(a.divisao)
    if partes:
        soma = sum((p for p, _ in partes), Decimal(0))
        if soma != 100:
            print(f"ATENÇÃO: a divisão soma {pct(soma)}, não 100%.")
        acumulado = Decimal(0)
        for i, (percentual, quem) in enumerate(partes):
            parte = r(total * percentual / 100) if i < len(partes) - 1 else r(total * soma / 100 - acumulado)
            acumulado += parte
            print(f"  {quem}: {pct(percentual)} = {brl(parte)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("reajuste", help="novo aluguel pelo índice acumulado")
    s.add_argument("--valor", type=float, required=True, help="aluguel atual")
    s.add_argument("--acumulado", type=float, help="índice acumulado de 12 meses, em %%")
    s.add_argument("--indices", type=float, nargs="+", help="variações mensais em %%")
    s.set_defaults(func=cmd_reajuste)

    s = sub.add_parser("indice", help="busca 12 meses do índice no Banco Central")
    s.add_argument("--serie", choices=sorted(SERIES_BCB), required=True)
    s.add_argument("--ate", required=True, help="último mês, aaaa-mm")
    s.add_argument("--valor", type=float, help="aluguel atual, para já calcular o novo")
    s.set_defaults(func=cmd_indice)

    s = sub.add_parser("atraso", help="multa, juros e correção por atraso")
    s.add_argument("--valor", type=float, required=True)
    s.add_argument("--vencimento", type=data, required=True)
    s.add_argument("--pagamento", type=data, default=date.today(), help="padrão: hoje")
    s.add_argument("--multa", type=float, default=10.0, help="%% (padrão 10)")
    s.add_argument("--juros-mes", type=float, default=1.0, help="%% ao mês (padrão 1)")
    s.add_argument("--correcao", type=float, help="variação do índice no período, em %%")
    s.set_defaults(func=cmd_atraso)

    s = sub.add_parser("rescisao", help="multa rescisória proporcional")
    s.add_argument("--multa-total", type=float, help="valor da multa contratual cheia")
    s.add_argument("--aluguel", type=float, help="alternativa: aluguel atual")
    s.add_argument("--n-alugueis", type=int, default=3, help="nº de aluguéis da multa (padrão 3)")
    s.add_argument("--prazo-meses", type=int, required=True)
    s.add_argument("--cumpridos", type=int, required=True, help="meses cumpridos")
    s.set_defaults(func=cmd_rescisao)

    s = sub.add_parser("prorata", help="aluguel proporcional aos dias de uso")
    s.add_argument("--valor", type=float, required=True)
    s.add_argument("--inicio", type=data, required=True)
    s.add_argument("--fim", type=data, required=True)
    s.add_argument("--base", type=int, choices=[30], help="use 30 para mês comercial")
    s.set_defaults(func=cmd_prorata)

    s = sub.add_parser("repasse", help="valor líquido ao proprietário")
    s.add_argument("--aluguel", type=float, required=True, help="aluguel recebido (base da taxa)")
    s.add_argument("--encargos", type=float, help="condomínio, IPTU etc. recebidos e repassados ao proprietário")
    s.add_argument("--acrescimos", type=float, help="multa e juros recebidos, se repassados")
    s.add_argument("--taxa-adm", type=float, required=True, help="%%")
    s.add_argument("--despesas", nargs="*", help='itens "valor:descrição"')
    s.set_defaults(func=cmd_repasse)

    s = sub.add_parser("comissao", help="comissão de venda e divisão")
    s.add_argument("--valor-venda", type=float, required=True)
    s.add_argument("--percentual", type=float, required=True)
    s.add_argument("--divisao", nargs="*", help='itens "percentual:quem"')
    s.set_defaults(func=cmd_comissao)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
