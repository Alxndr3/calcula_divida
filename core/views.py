from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import csv
from io import StringIO
from datetime import datetime, date
from .models import CalculoFinanciamento
from django.shortcuts import get_object_or_404


def index(request):
    """Página principal do calculador de financiamento"""
    return render(request, 'core/financiamento.html')


@csrf_exempt
@require_http_methods(["POST"])
def calcular_financiamento(request):
    """API endpoint para calcular o financiamento"""
    try:
        data = json.loads(request.body)

        valor_financiado = float(data.get('valor_financiado', 100000))
        taxa_juros = float(data.get('taxa_juros', 0.8))
        prazo = int(data.get('prazo', 120))
        amortizacoes_extras = data.get('amortizacoes_extras', {})
        parcelas_pagas = data.get('parcelas_pagas', {})

        # Processar data do primeiro vencimento
        data_primeiro_vencimento_str = data.get('data_primeiro_vencimento', '')
        if data_primeiro_vencimento_str:
            try:
                data_primeiro_vencimento = datetime.strptime(data_primeiro_vencimento_str, '%Y-%m-%d').date()
            except ValueError:
                data_primeiro_vencimento = date.today()
        else:
            data_primeiro_vencimento = date.today()

        # Gerar tabela usando métodos estáticos
        tabela = CalculoFinanciamento.gerar_tabela_price_static(
            valor_financiado, taxa_juros, prazo, amortizacoes_extras, data_primeiro_vencimento
        )

        # Calcular parcela normal
        parcela_normal = CalculoFinanciamento.calcular_pmt_static(
            valor_financiado, taxa_juros, prazo
        )

        # Calcular total efetivamente pago e parcelas restantes
        total_efetivamente_pago = 0
        parcelas_pagas_count = 0

        for parcela in tabela:
            numero_str = str(parcela['numero'])
            if parcelas_pagas.get(numero_str, False):
                total_efetivamente_pago += parcela['parcela_paga']
                parcelas_pagas_count += 1

        # Calcular totais
        totais = {
            'total_juros': sum(p['juros'] for p in tabela),
            'total_pago': sum(p['parcela_normal'] for p in tabela),
            'total_amortizacao_extra': sum(p['amortizacao_extra'] for p in tabela),
            'parcelas_restantes': len(tabela) - parcelas_pagas_count  # Subtrair parcelas já pagas
        }

        return JsonResponse({
            'success': True,
            'tabela': tabela,
            'parcela_normal': round(parcela_normal, 2),
            'totais': totais,
            'total_efetivamente_pago': round(total_efetivamente_pago, 2)
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def exportar_csv(request):
    """Exporta a tabela de financiamento em formato CSV"""
    try:
        data = json.loads(request.body)

        valor_financiado = float(data.get('valor_financiado', 100000))
        taxa_juros = float(data.get('taxa_juros', 0.8))
        prazo = int(data.get('prazo', 120))
        amortizacoes_extras = data.get('amortizacoes_extras', {})
        parcelas_pagas = data.get('parcelas_pagas', {})

        # Processar data do primeiro vencimento
        data_primeiro_vencimento_str = data.get('data_primeiro_vencimento', '')
        if data_primeiro_vencimento_str:
            try:
                data_primeiro_vencimento = datetime.strptime(data_primeiro_vencimento_str, '%Y-%m-%d').date()
            except ValueError:
                data_primeiro_vencimento = date.today()
        else:
            data_primeiro_vencimento = date.today()

        # Gerar tabela
        tabela = CalculoFinanciamento.gerar_tabela_price_static(
            valor_financiado, taxa_juros, prazo, amortizacoes_extras, data_primeiro_vencimento
        )

        # Criar CSV
        output = StringIO()
        writer = csv.writer(output)

        # Cabeçalho
        writer.writerow([
            'Parcela', 'Data Vencimento', 'Pago', 'Saldo Inicial', 'Juros', 'Amortização',
            'Parcela Normal', 'Amortização Extra', 'Parcela Paga', 'Saldo Final'
        ])

        # Dados
        for parcela in tabela:
            numero_str = str(parcela['numero'])
            pago = 'Sim' if parcelas_pagas.get(numero_str, False) else 'Não'
            writer.writerow([
                parcela['numero'],
                parcela['data_vencimento'],
                pago,
                parcela['saldo_inicial'],
                parcela['juros'],
                parcela['amortizacao'],
                parcela['parcela_normal'],
                parcela['amortizacao_extra'],
                parcela['parcela_paga'],
                parcela['saldo_final']
            ])

        # Preparar resposta HTTP
        csv_content = output.getvalue()
        response = HttpResponse(csv_content.encode('utf-8'), content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="financiamento_price.csv"'

        return response

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def salvar_contrato(request):
    """Salva ou atualiza um contrato com todas as informações"""
    try:
        data = json.loads(request.body)

        numero_contrato = data.get('numero_contrato', '').strip()
        if not numero_contrato:
            return JsonResponse({
                'success': False,
                'error': 'Número do contrato é obrigatório'
            }, status=400)

        # Tentar encontrar contrato existente ou criar novo
        contrato, created = CalculoFinanciamento.objects.get_or_create(
            numero_contrato=numero_contrato,
            defaults={
                'valor_financiado': float(data.get('valor_financiado', 100000)),
                'taxa_juros': float(data.get('taxa_juros', 0.8)),
                'prazo': int(data.get('prazo', 120)),
                'data_primeiro_vencimento': data.get('data_primeiro_vencimento', date.today().isoformat()),
                'amortizacoes_extras': data.get('amortizacoes_extras', {}),
                'parcelas_pagas': data.get('parcelas_pagas', {})
            }
        )

        if not created:
            # Atualizar contrato existente
            contrato.valor_financiado = float(data.get('valor_financiado', contrato.valor_financiado))
            contrato.taxa_juros = float(data.get('taxa_juros', contrato.taxa_juros))
            contrato.prazo = int(data.get('prazo', contrato.prazo))
            contrato.data_primeiro_vencimento = data.get('data_primeiro_vencimento', contrato.data_primeiro_vencimento)
            contrato.amortizacoes_extras = data.get('amortizacoes_extras', contrato.amortizacoes_extras)
            contrato.parcelas_pagas = data.get('parcelas_pagas', contrato.parcelas_pagas)
            contrato.save()

        return JsonResponse({
            'success': True,
            'contrato_id': contrato.id,
            'numero_contrato': contrato.numero_contrato,
            'created': created,
            'message': f'Contrato {"criado" if created else "atualizado"} com sucesso'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["GET"])
def carregar_contrato(request, numero_contrato):
    """Carrega um contrato específico"""
    try:
        contrato = get_object_or_404(CalculoFinanciamento, numero_contrato=numero_contrato)

        return JsonResponse({
            'success': True,
            'contrato': {
                'id': contrato.id,
                'numero_contrato': contrato.numero_contrato,
                'valor_financiado': float(contrato.valor_financiado),
                'taxa_juros': float(contrato.taxa_juros),
                'prazo': contrato.prazo,
                'data_primeiro_vencimento': contrato.data_primeiro_vencimento.isoformat(),
                'amortizacoes_extras': contrato.amortizacoes_extras,
                'parcelas_pagas': contrato.parcelas_pagas,
                'criado_em': contrato.criado_em.isoformat(),
                'atualizado_em': contrato.atualizado_em.isoformat()
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


@require_http_methods(["GET"])
def listar_contratos(request):
    """Lista todos os contratos salvos"""
    try:
        contratos = CalculoFinanciamento.objects.all().order_by('-atualizado_em')

        contratos_list = []
        for contrato in contratos:
            contratos_list.append({
                'id': contrato.id,
                'numero_contrato': contrato.numero_contrato,
                'valor_financiado': float(contrato.valor_financiado),
                'prazo': contrato.prazo,
                'criado_em': contrato.criado_em.isoformat(),
                'atualizado_em': contrato.atualizado_em.isoformat()
            })

        return JsonResponse({
            'success': True,
            'contratos': contratos_list
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)
