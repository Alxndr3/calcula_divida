# Calculadora de Financiamento Price com Amortizações Extras

Este projeto Django cria uma aplicação web completa para calcular financiamentos usando o sistema Price com possibilidade de amortizações extras.

## Funcionalidades Principais

- ✅ Cálculo de financiamento Price
- ✅ Interface web responsiva (similar ao design original)
- ✅ Adição de amortizações extras por parcela
- ✅ Recálculo automático da tabela
- ✅ Exportação para CSV com datas de vencimento
- ✅ API RESTful para integração
- ✅ Destaque visual para parcelas com amortização extra
- ✅ **NOVO:** Campo para definir data do primeiro vencimento
- ✅ **NOVO:** Datas de vencimento calculadas automaticamente para todas as parcelas
- ✅ **NOVO:** Tabela mostra datas de vencimento de cada parcela
- ✅ **CORRIGIDO:** Campo "Total Pago" agora mostra apenas parcelas normais
- ✅ **NOVO:** Campo "Total Efetivamente Pago" mostra apenas parcelas efetivamente pagas
- ✅ **NOVO:** Checkboxes em cada linha para marcar parcelas como pagas
- ✅ **NOVO:** Recálculo automático do "Total Efetivamente Pago" baseado nas parcelas marcadas
- ✅ **NOVO:** Sistema de contratos para salvar/carregar cálculos
- ✅ **NOVO:** Campo de número do contrato único
- ✅ **NOVO:** Persistência de amortizações extras e pagamentos por contrato
- ✅ **NOVO:** Trava de segurança para pagamentos (checkboxes irreversíveis)

## Estrutura do Projeto

```
calcula_divida/
├── calcula_divida/          # Configurações do projeto Django
│   ├── settings.py          # Configurações principais
│   ├── urls.py             # URLs principais
│   └── ...
├── core/                   # App principal
│   ├── models.py           # Modelo CalculoFinanciamento
│   ├── views.py            # Views e APIs
│   ├── urls.py            # URLs do app
│   └── ...
├── templates/core/         # Templates HTML
│   └── financiamento.html  # Interface principal
├── manage.py              # Script de gerenciamento Django
├── venv/                  # Ambiente virtual Python

```

## Como Executar

### 1. Configurar o ambiente

```bash
# Ativar o ambiente virtual
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências (se necessário)
pip install django
```

### 2. Executar migrações

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Iniciar o servidor

```bash
python manage.py runserver
```

### 4. Acessar a aplicação

Abra o navegador e acesse: `http://localhost:8000`

### 5. Acessar o Django Admin (opcional)

Para gerenciamento avançado de contratos e pagamentos:

```bash
# Criar superusuário (se necessário)
python manage.py createsuperuser

# Acessar admin
# Abra: http://localhost:8000/admin/
```

## Django Admin Interface

A aplicação inclui uma interface administrativa completa para gerenciamento de contratos de financiamento:

### Funcionalidades do Admin

- **Lista de Contratos**: Visualização de todos os contratos com filtros por data
- **Edição de Contratos**: Formulário personalizado para editar configurações de financiamento
- **Gerenciamento de Pagamentos**: Interface dedicada para marcar/desmarcar parcelas como pagas
- **Remoção em Massa**: Ação para remover múltiplos contratos com confirmação
- **Campo Especializado**: Textarea para gerenciar lista de parcelas pagas

### Como Usar o Admin

1. **Acesse** `http://localhost:8000/admin/` e faça login
2. **Visualize contratos** na lista principal do modelo `CalculoFinanciamento`
3. **Edite contratos** clicando no número do contrato
4. **Gerencie pagamentos** clicando no link "Gerenciar pagamentos" na coluna ações
5. **Remova contratos** selecionando múltiplos e usando a ação "🗑️ Remover contratos selecionados"

### Segurança de Pagamentos

- **Interface Web**: Checkboxes irreversíveis - uma vez marcado como pago, não pode ser desmarcado
- **Admin Interface**: Permite reversão de pagamentos para correções administrativas
- **Confirmações**: Diálogos obrigatórios para ações destrutivas

### Campos do Admin

- **Informações Básicas**: Número do contrato, valor financiado, taxa de juros, prazo, data do primeiro vencimento
- **Pagamentos**: Amortizações extras e lista de parcelas efetivamente pagas
- **Metadados**: Datas de criação e atualização (somente leitura)

## API Endpoints

### POST `/calcular/`
Calcula o financiamento com base nos parâmetros fornecidos.

**Payload:**
```json
{
    "valor_financiado": 100000,
    "taxa_juros": 0.8,
    "prazo": 120,
    "amortizacoes_extras": {
        "1": 5000,
        "12": 10000
    }
}
```

**Resposta:**
```json
{
    "success": true,
    "tabela": [...],
    "parcela_normal": 1434.26,
    "totais": {
        "total_juros": 72111.20,
        "total_pago": 172111.20,
        "total_amortizacao_extra": 15000,
        "parcelas_restantes": 120
    }
}
```

### POST `/exportar-csv/`
Exporta a tabela de financiamento em formato CSV.

### POST `/salvar-contrato/`
Salva ou atualiza um contrato com todas as informações.

**Payload:**
```json
{
    "numero_contrato": "CONT-001",
    "valor_financiado": 100000,
    "taxa_juros": 0.8,
    "prazo": 120,
    "data_primeiro_vencimento": "2024-12-01",
    "amortizacoes_extras": {"1": 5000},
    "parcelas_pagas": {"1": true, "2": true}
}
```

### GET `/carregar-contrato/{numero_contrato}/`
Carrega um contrato específico.

### GET `/listar-contratos/`
Lista todos os contratos salvos.

## Funcionalidades Implementadas

### Frontend (HTML/JavaScript)
- Interface responsiva com Tailwind CSS
- Formulário interativo para entrada de dados
- Tabela dinâmica de parcelas
- Campos para amortizações extras por parcela
- Recálculo automático com debounce
- Exportação de CSV via download
- Formatação de valores em Real brasileiro
- Destaque visual para parcelas com amortização extra

### Backend (Django)
- Modelo `CalculoFinanciamento` para persistência de dados
- Métodos estáticos para cálculos (reutilizáveis)
- API RESTful para cálculos
- Exportação de CSV server-side
- Validação de entrada de dados
- Tratamento de erros

### Cálculos Financeiros
- Fórmula PMT do sistema Price
- Cálculo de juros por parcela
- Amortização com valores extras
- Recalculo de saldo devedor
- Totalizações automáticas

### Novas Funcionalidades de Data
- Campo de data para definir o primeiro vencimento
- Cálculo automático das datas de vencimento de todas as parcelas
- Exibição das datas na tabela de parcelas
- Exportação CSV inclui coluna de datas de vencimento
- Data padrão definida como 30 dias a partir da data atual
- Recálculo automático quando a data é alterada

### Correção do Cálculo de Totais
- **Total Pago**: Agora mostra apenas a soma das parcelas normais (sem amortizações extras)
- **Total Efetivamente Pago**: Novo campo que mostra apenas parcelas efetivamente pagas
- Correção conceitual: Amortizações extras são pagamentos adicionais, não parte das parcelas regulares
- Interface atualizada com novo campo para maior clareza

### Controle de Pagamentos Efetivos
- **Checkboxes por parcela**: Cada linha da tabela tem um checkbox para marcar se foi paga
- **Cálculo dinâmico**: "Total Efetivamente Pago" recalcula automaticamente baseado nas parcelas marcadas
- **Parcelas restantes atualizadas**: Contador subtrai automaticamente as parcelas marcadas como pagas
- **Diferenciação clara**: Separa projeções de pagamentos reais
- **CSV atualizado**: Exportação inclui coluna "Pago" indicando status de cada parcela
- **Estado persistente**: Checkboxes mantêm estado durante a sessão

### Sistema de Contratos
- **Número único do contrato**: Identificação exclusiva para cada financiamento
- **Salvamento completo**: Armazena todos os dados (valores, datas, amortizações, pagamentos)
- **Carregamento rápido**: Recupera todas as configurações de um contrato específico
- **Lista de contratos**: Visualização de todos os contratos salvos
- **Atualização automática**: Campo `atualizado_em` para controle de versão
- **Persistência de estado**: Amortizações extras e pagamentos mantidos por contrato

### Trava de Segurança para Pagamentos
- **Checkboxes irreversíveis**: Uma vez marcado como pago, não pode ser desmarcado pela interface web
- **Confirmação obrigatória**: Diálogo de confirmação antes de marcar parcela como paga
- **Alteração apenas via Admin**: Modificações posteriores requerem acesso ao Django Admin
- **Indicação visual**: Ícone 🔒 para parcelas com trava ativada
- **Estilo diferenciado**: Checkbox vermelho para itens bloqueados
- **Prevenção de erros**: Evita desfazer pagamentos acidentalmente

## Melhorias Futuras

- [ ] Autenticação de usuários
- [ ] Histórico de cálculos por usuário
- [ ] Gráficos interativos
- [ ] Comparação de cenários
- [ ] Exportação em outros formatos (PDF, Excel)
- [ ] Cálculos de outros sistemas (SAC, etc.)

## Tecnologias Utilizadas

- **Backend**: Django 5.2.7, Python 3.11
- **Frontend**: HTML5, JavaScript ES6, Tailwind CSS
- **Banco de Dados**: SQLite (desenvolvimento)
- **Formatação**: Intl.NumberFormat para valores monetários

## Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## Documentação em Inglês

Para a documentação completa em inglês, consulte o arquivo [README_EN.md](README_EN.md).

## Autor

Aplicação Django desenvolvida para cálculo de financiamentos Price com sistema completo de amortizações extras e controle de pagamentos.