from django.db import models
import json
import math
from datetime import datetime, date
from dateutil.relativedelta import relativedelta


class CalculoFinanciamento(models.Model):
    numero_contrato = models.CharField(max_length=50, unique=True, default='TEMP')  # Número único do contrato
    valor_financiado = models.DecimalField(max_digits=12, decimal_places=2)
    taxa_juros = models.DecimalField(max_digits=5, decimal_places=2)  # Taxa mensal em %
    prazo = models.IntegerField()  # Prazo em meses
    data_primeiro_vencimento = models.DateField(default=date.today)  # Data do primeiro vencimento
    amortizacoes_extras = models.JSONField(default=dict, blank=True)
    parcelas_pagas = models.JSONField(default=dict, blank=True)  # Parcelas efetivamente pagas
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    
    @staticmethod
    def calcular_pmt_static(valor_financiado, taxa_juros, prazo):
        """Calcula a parcela fixa do sistema Price (método estático)"""
        pv = float(valor_financiado)
        taxa = float(taxa_juros) / 100
        n = int(prazo)
        
        if taxa == 0:
            return pv / n
        
        return pv * (taxa * (1 + taxa) ** n) / ((1 + taxa) ** n - 1)
    
    @staticmethod
    def gerar_tabela_price_static(valor_financiado, taxa_juros, prazo, amortizacoes_extras=None, data_primeiro_vencimento=None):
        """Gera a tabela completa do financiamento Price com amortizações extras e datas (método estático)"""
        if amortizacoes_extras is None:
            amortizacoes_extras = {}
        if data_primeiro_vencimento is None:
            data_primeiro_vencimento = date.today()

        i = float(taxa_juros) / 100
        saldo_devedor = float(valor_financiado)
        parcelas = []
        parcelas_pagas = 0
        prazo_int = int(prazo)

        while saldo_devedor > 0.01 and parcelas_pagas < prazo_int * 2:
            parcelas_pagas += 1
            numero_parcela_atual = len(parcelas) + 1

            # Calcular data de vencimento desta parcela
            data_vencimento = data_primeiro_vencimento + relativedelta(months=numero_parcela_atual - 1)

            juros = saldo_devedor * i
            parcela_normal = CalculoFinanciamento.calcular_pmt_static(valor_financiado, taxa_juros, prazo)

            # Verifica se há amortização extra para esta parcela
            amortizacao_extra = 0
            if str(numero_parcela_atual) in amortizacoes_extras:
                amortizacao_extra = float(amortizacoes_extras[str(numero_parcela_atual)])

            parcela_paga = parcela_normal + amortizacao_extra
            amortizacao = parcela_paga - juros
            novo_saldo = max(0, saldo_devedor - amortizacao)

            parcelas.append({
                'numero': numero_parcela_atual,
                'data_vencimento': data_vencimento.strftime('%d/%m/%Y'),
                'saldo_inicial': round(saldo_devedor, 2),
                'juros': round(juros, 2),
                'amortizacao': round(amortizacao, 2),
                'parcela_normal': round(parcela_normal, 2),
                'amortizacao_extra': round(amortizacao_extra, 2),
                'parcela_paga': round(parcela_paga, 2),
                'saldo_final': round(novo_saldo, 2)
            })

            saldo_devedor = novo_saldo

        return parcelas
    
    def calcular_pmt(self):
        """Calcula a parcela fixa do sistema Price"""
        return self.calcular_pmt_static(self.valor_financiado, self.taxa_juros, self.prazo)
    
    def gerar_tabela_price(self):
        """Gera a tabela completa do financiamento Price com amortizações extras"""
        return self.gerar_tabela_price_static(
            self.valor_financiado,
            self.taxa_juros,
            self.prazo,
            self.amortizacoes_extras,
            self.data_primeiro_vencimento
        )
    
    def calcular_totais(self):
        """Calcula os totais do financiamento"""
        tabela = self.gerar_tabela_price()

        return {
            'total_juros': sum(p['juros'] for p in tabela),
            'total_pago': sum(p['parcela_normal'] for p in tabela),  # Apenas parcelas normais, sem amortizações extras
            'total_amortizacao_extra': sum(p['amortizacao_extra'] for p in tabela),
            'parcelas_restantes': len(tabela)
        }
    
    def __str__(self):
        return f"Financiamento - R$ {self.valor_financiado} - {self.prazo} meses"
