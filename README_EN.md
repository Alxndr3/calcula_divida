# Price Financing Calculator with Extra Amortizations

This Django project creates a complete web application to calculate financing using the Price system with the possibility of extra amortizations.

## Main Features

- ✅ Price financing calculation
- ✅ Responsive web interface (similar to original design)
- ✅ Addition of extra amortizations per installment
- ✅ Automatic table recalculation
- ✅ CSV export with due dates
- ✅ RESTful API for integration
- ✅ Visual highlighting for installments with extra amortization
- ✅ **NEW:** Field to define first due date
- ✅ **NEW:** Due dates automatically calculated for all installments
- ✅ **NEW:** Table shows due dates for each installment
- ✅ **FIXED:** "Total Paid" field now shows only normal installments
- ✅ **NEW:** "Total Effectively Paid" field shows only effectively paid installments
- ✅ **NEW:** Checkboxes in each row to mark installments as paid
- ✅ **NEW:** Automatic recalculation of "Total Effectively Paid" based on marked installments
- ✅ **NEW:** Contract system to save/load calculations
- ✅ **NEW:** Unique contract number field
- ✅ **NEW:** Persistence of extra amortizations and payments per contract
- ✅ **NEW:** Security lock for payments (irreversible checkboxes)

## Project Structure

```
calcula_divida/
├── calcula_divida/          # Django project settings
│   ├── settings.py          # Main settings
│   ├── urls.py             # Main URLs
│   └── ...
├── core/                   # Main app
│   ├── models.py           # CalculoFinanciamento model
│   ├── views.py            # Views and APIs
│   ├── urls.py             # App URLs
│   └── ...
├── templates/core/         # HTML templates
│   └── financiamento.html  # Main interface
├── manage.py              # Django management script
├── venv/                  # Python virtual environment

```

## How to Run

### 1. Set up the environment

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies (if necessary)
pip install django
```

### 2. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Start the server

```bash
python manage.py runserver
```

### 4. Access the application

Open your browser and go to: `http://localhost:8000`

### 5. Access Django Admin (optional)

For advanced contract and payment management:

```bash
# Create superuser (if necessary)
python manage.py createsuperuser

# Access admin
# Go to: http://localhost:8000/admin/
```

## Django Admin Interface

The application includes a complete administrative interface for managing financing contracts:

### Admin Features

- **Contract List**: Filterable list with contract details and payment counts
- **Contract Editing**: Custom form for editing financing settings
- **Payment Management**: Dedicated interface for marking/unmarking installment payments
- **Bulk Deletion**: Action to remove multiple contracts with confirmation
- **Specialized Field**: Textarea for managing paid installments list

### How to Use Admin

1. **Access** `http://localhost:8000/admin/` and log in
2. **View contracts** in the main list of the `CalculoFinanciamento` model
3. **Edit contracts** by clicking on the contract number
4. **Manage payments** by clicking the "Gerenciar pagamentos" link in the actions column
5. **Remove contracts** by selecting multiple and using the "🗑️ Remover contratos selecionados" action

### Payment Security

- **Web Interface**: Irreversible checkboxes - once marked as paid, cannot be unmarked
- **Admin Interface**: Allows reversal of payment statuses for corrections
- **Confirmations**: Required confirmations for destructive actions

### Admin Fields

- **Basic Information**: Contract number, financed amount, interest rate, term, first due date
- **Payments**: Extra amortizations and list of effectively paid installments
- **Metadata**: Creation and update dates (read-only)

## API Endpoints

### POST `/calcular/`
Calculates financing based on provided parameters.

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

**Response:**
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
Exports the financing table in CSV format.

### POST `/salvar-contrato/`
Saves or updates a contract with all information.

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
Loads a specific contract.

### GET `/listar-contratos/`
Lists all saved contracts.

## Implemented Features

### Frontend (HTML/JavaScript)
- Responsive interface with Tailwind CSS
- Interactive form for data input
- Dynamic table of installments
- Fields for extra amortizations per installment
- Automatic recalculation with debounce
- CSV export via download
- Brazilian currency formatting
- Visual highlighting for installments with extra amortization

### Backend (Django)
- `CalculoFinanciamento` model for data persistence
- Static methods for calculations (reusable)
- RESTful API for calculations
- Server-side CSV export (more secure)
- Input data validation
- Error handling

### Financial Calculations
- PMT formula for Price system
- Interest calculation per installment
- Amortization with extra amounts
- Balance recalculation
- Automatic totals

### New Date Features
- Date field to define first due date
- Automatic calculation of due dates for all installments
- Due date display in installment table
- CSV export includes due date column
- Default date set to 30 days from current date
- Automatic recalculation when date is changed

### Effective Payment Control
- **Checkboxes per installment**: Each table row has a checkbox to mark if paid
- **Dynamic calculation**: "Total Effectively Paid" recalculates automatically based on marked installments
- **Updated remaining installments**: Counter automatically subtracts marked installments
- **Clear differentiation**: Separates projections from actual payments
- **Updated CSV**: Export includes "Paid" column indicating status of each installment
- **Persistent state**: Checkboxes maintain state during session

### Contract System
- **Unique contract number**: Exclusive identification for each financing
- **Complete saving**: Stores all data (values, dates, extra amortizations, payments)
- **Quick loading**: Retrieves all settings for a specific contract
- **Contract list**: Visualization of all saved contracts
- **Automatic updating**: `atualizado_em` field for version control
- **State persistence**: Extra amortizations and payments maintained per contract

### Payment Security Lock
- **Irreversible checkboxes**: Once marked as paid, cannot be unmarked from web interface (only via Django Admin)
- **Mandatory confirmation**: Confirmation dialog before marking installment as paid
- **Admin-only alteration**: Subsequent changes require Admin interface access
- **Visual indication**: 🔒 icon for locked installments
- **Differentiated styling**: Red checkbox for blocked items
- **Error prevention**: Avoids accidentally undoing payments

## Future Improvements

- [ ] User authentication
- [ ] Calculation history per user
- [ ] Interactive graphs
- [ ] Scenario comparison
- [ ] Export in other formats (PDF, Excel)
- [ ] Calculations for other systems (SAC, etc.)

## Technologies Used

- **Backend**: Django 5.2.7, Python 3.11
- **Frontend**: HTML5, JavaScript ES6, Tailwind CSS
- **Database**: SQLite (development)
- **Formatting**: Intl.NumberFormat for currency values

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

Django application developed for Price financing calculations with complete extra amortization system and payment control.