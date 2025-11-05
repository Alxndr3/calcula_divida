from django.contrib import admin
from django import forms
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import path
from django.utils.html import format_html
from django.contrib.admin.widgets import FilteredSelectMultiple
from .models import CalculoFinanciamento


class CalculoFinanciamentoAdminForm(forms.ModelForm):
    """Form personalizado para o admin do CalculoFinanciamento"""

    # Campo para gerenciar parcelas pagas
    parcelas_pagas_lista = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 10,
            'cols': 50,
            'placeholder': 'Digite os números das parcelas pagas separados por vírgula\nExemplo: 1,2,5,10,15'
        }),
        help_text='Digite os números das parcelas que foram efetivamente pagas, separados por vírgula.'
    )

    class Meta:
        model = CalculoFinanciamento
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Converter o JSON para lista de strings para exibição
            parcelas_pagas = self.instance.parcelas_pagas or {}
            parcelas_pagas_lista = [str(k) for k, v in parcelas_pagas.items() if v]
            self.fields['parcelas_pagas_lista'].initial = ', '.join(parcelas_pagas_lista)

    def clean_parcelas_pagas_lista(self):
        """Converter a lista de parcelas pagas de volta para JSON"""
        data = self.cleaned_data.get('parcelas_pagas_lista', '')
        if not data.strip():
            return {}

        try:
            # Separar por vírgula e converter para inteiros
            parcelas = [int(x.strip()) for x in data.split(',') if x.strip()]
            # Criar dicionário com True para parcelas pagas
            return {str(p): True for p in parcelas}
        except ValueError:
            raise forms.ValidationError('Formato inválido. Use apenas números separados por vírgula.')

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Salvar o campo processado
        instance.parcelas_pagas = self.cleaned_data.get('parcelas_pagas_lista', {})
        if commit:
            instance.save()
        return instance


@admin.register(CalculoFinanciamento)
class CalculoFinanciamentoAdmin(admin.ModelAdmin):
    """Admin personalizado para CalculoFinanciamento"""

    form = CalculoFinanciamentoAdminForm
    list_display = ('numero_contrato', 'valor_financiado', 'prazo', 'parcelas_pagas_count', 'criado_em', 'atualizado_em')
    list_filter = ('criado_em', 'atualizado_em', 'prazo')
    search_fields = ('numero_contrato',)
    readonly_fields = ('criado_em', 'atualizado_em')
    ordering = ('-atualizado_em',)

    fieldsets = (
        ('Informações Básicas', {
            'fields': ('numero_contrato', 'valor_financiado', 'taxa_juros', 'prazo', 'data_primeiro_vencimento')
        }),
        ('Pagamentos', {
            'fields': ('amortizacoes_extras', 'parcelas_pagas_lista'),
            'description': 'Configure as amortizações extras e marque as parcelas que foram efetivamente pagas.'
        }),
        ('Metadados', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )

    actions = ['remover_contratos_selecionados']

    def parcelas_pagas_count(self, obj):
        """Conta quantas parcelas foram marcadas como pagas"""
        if obj.parcelas_pagas:
            return sum(1 for v in obj.parcelas_pagas.values() if v)
        return 0
    parcelas_pagas_count.short_description = 'Parcelas Pagas'

    def remover_contratos_selecionados(self, request, queryset):
        """Ação para remover contratos selecionados"""
        count = queryset.count()
        if count == 0:
            self.message_user(request, 'Nenhum contrato selecionado.', messages.WARNING)
            return

        # Mostrar confirmação
        contratos = list(queryset.values_list('numero_contrato', flat=True))
        contratos_str = ', '.join(contratos[:5])  # Mostrar apenas os primeiros 5
        if len(contratos) > 5:
            contratos_str += f' e mais {len(contratos) - 5} contratos'

        if 'confirm' in request.POST:
            # Executar remoção
            deleted_count = queryset.delete()[0]
            self.message_user(
                request,
                f'{deleted_count} contrato(s) removido(s) com sucesso.',
                messages.SUCCESS
            )
            return redirect(request.get_full_path())

        # Mostrar página de confirmação
        context = {
            'title': 'Confirmar Remoção de Contratos',
            'contratos': contratos_str,
            'count': count,
            'queryset': queryset,
            'action_name': 'remover_contratos_selecionados',
        }

        return self._remover_contratos_view(request, context)

    remover_contratos_selecionados.short_description = '🗑️ Remover contratos selecionados'

    def _remover_contratos_view(self, request, context):
        """View personalizada para confirmação de remoção"""
        from django.template.response import TemplateResponse

        if request.method == 'POST' and 'confirm' in request.POST:
            # Redirecionar para executar a ação
            return self.remover_contratos_selecionados(request, context['queryset'])

        # Renderizar template de confirmação
        return TemplateResponse(request, 'admin/remover_contratos_confirmacao.html', context)

    def get_urls(self):
        """Adicionar URLs personalizadas"""
        urls = super().get_urls()
        custom_urls = [
            path('<int:contrato_id>/gerenciar-pagamentos/',
                 self.admin_site.admin_view(self.gerenciar_pagamentos_view),
                 name='core_calculofinanciamento_gerenciar_pagamentos'),
        ]
        return custom_urls + urls

    def gerenciar_pagamentos_view(self, request, contrato_id):
        """View para gerenciar pagamentos de um contrato específico"""
        contrato = self.get_object(request, contrato_id)
        if not contrato:
            messages.error(request, 'Contrato não encontrado.')
            return redirect('admin:core_calculofinanciamento_changelist')

        # Gerar tabela de parcelas
        tabela = contrato.gerar_tabela_price()

        context = {
            'contrato': contrato,
            'tabela': tabela,
            'title': f'Gerenciar Pagamentos - {contrato.numero_contrato}',
        }

        from django.template.response import TemplateResponse
        return TemplateResponse(request, 'admin/gerenciar_pagamentos.html', context)

    def save_model(self, request, obj, form, change):
        """Salvar modelo com validações adicionais"""
        # Validar número do contrato único (exceto para o próprio objeto)
        if CalculoFinanciamento.objects.filter(numero_contrato=obj.numero_contrato).exclude(pk=obj.pk).exists():
            messages.error(request, f'O número do contrato "{obj.numero_contrato}" já está em uso.')
            return

        super().save_model(request, obj, form, change)

        if change:
            messages.success(request, f'Contrato "{obj.numero_contrato}" atualizado com sucesso.')
        else:
            messages.success(request, f'Contrato "{obj.numero_contrato}" criado com sucesso.')

    def delete_model(self, request, obj):
        """Remover modelo com confirmação"""
        numero_contrato = obj.numero_contrato
        super().delete_model(request, obj)
        messages.success(request, f'Contrato "{numero_contrato}" removido com sucesso.')

    def delete_queryset(self, request, queryset):
        """Remover múltiplos modelos"""
        count = queryset.count()
        contratos = list(queryset.values_list('numero_contrato', flat=True))
        super().delete_queryset(request, queryset)
        contratos_str = ', '.join(contratos[:3])
        if len(contratos) > 3:
            contratos_str += f' e mais {len(contratos) - 3}'
        messages.success(request, f'{count} contrato(s) removido(s): {contratos_str}')
