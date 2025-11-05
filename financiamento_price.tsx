import React, { useState, useMemo } from 'react';
import { Download } from 'lucide-react';

const FinanciamentoPrice = () => {
  const [valorFinanciado, setValorFinanciado] = useState(100000);
  const [taxaJuros, setTaxaJuros] = useState(0.8);
  const [prazo, setPrazo] = useState(120);
  const [amortizacoes, setAmortizacoes] = useState({});

  const calcularPMT = (pv, taxa, n) => {
    const i = taxa / 100;
    return pv * (i * Math.pow(1 + i, n)) / (Math.pow(1 + i, n) - 1);
  };

  const tabela = useMemo(() => {
    const i = taxaJuros / 100;
    let saldoDevedor = valorFinanciado;
    const parcelas = [];
    let parcelasPagas = 0;

    while (saldoDevedor > 0.01 && parcelasPagas < prazo * 2) {
      parcelasPagas++;
      const numeroParcelaAtual = parcelas.length + 1;
      
      const juros = saldoDevedor * i;
      const parcelaNormal = calcularPMT(valorFinanciado, taxaJuros, prazo);
      
      const amortizacaoExtra = amortizacoes[numeroParcelaAtual] || 0;
      const parcelaPaga = parcelaNormal + amortizacaoExtra;
      
      const amortizacao = parcelaPaga - juros;
      const novoSaldo = Math.max(0, saldoDevedor - amortizacao);
      
      parcelas.push({
        numero: numeroParcelaAtual,
        saldoInicial: saldoDevedor,
        juros: juros,
        amortizacao: amortizacao,
        parcelaNormal: parcelaNormal,
        amortizacaoExtra: amortizacaoExtra,
        parcelaPaga: parcelaPaga,
        saldoFinal: novoSaldo
      });
      
      saldoDevedor = novoSaldo;
    }
    
    return parcelas;
  }, [valorFinanciado, taxaJuros, prazo, amortizacoes]);

  const handleAmortizacaoChange = (numeroParcela, valor) => {
    const novasAmortizacoes = { ...amortizacoes };
    const valorNumerico = parseFloat(valor) || 0;
    
    if (valorNumerico > 0) {
      novasAmortizacoes[numeroParcela] = valorNumerico;
    } else {
      delete novasAmortizacoes[numeroParcela];
    }
    
    setAmortizacoes(novasAmortizacoes);
  };

  const totais = useMemo(() => {
    return {
      totalJuros: tabela.reduce((sum, p) => sum + p.juros, 0),
      totalPago: tabela.reduce((sum, p) => sum + p.parcelaPaga, 0),
      totalAmortizacaoExtra: tabela.reduce((sum, p) => sum + p.amortizacaoExtra, 0)
    };
  }, [tabela]);

  const exportarCSV = () => {
    let csv = 'Parcela,Saldo Inicial,Juros,Amortização,Parcela Normal,Amortização Extra,Parcela Paga,Saldo Final\n';
    
    tabela.forEach(p => {
      csv += `${p.numero},${p.saldoInicial.toFixed(2)},${p.juros.toFixed(2)},${p.amortizacao.toFixed(2)},${p.parcelaNormal.toFixed(2)},${p.amortizacaoExtra.toFixed(2)},${p.parcelaPaga.toFixed(2)},${p.saldoFinal.toFixed(2)}\n`;
    });
    
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'financiamento_price.csv';
    link.click();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto">
        <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
          <h1 className="text-3xl font-bold text-indigo-900 mb-6">Financiamento Price com Amortizações Extras</h1>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Valor Financiado (R$)
              </label>
              <input
                type="number"
                value={valorFinanciado}
                onChange={(e) => setValorFinanciado(parseFloat(e.target.value) || 0)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Taxa de Juros Mensal (%)
              </label>
              <input
                type="number"
                step="0.01"
                value={taxaJuros}
                onChange={(e) => setTaxaJuros(parseFloat(e.target.value) || 0)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Prazo (meses)
              </label>
              <input
                type="number"
                value={prazo}
                onChange={(e) => setPrazo(parseInt(e.target.value) || 0)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 bg-indigo-50 p-4 rounded-lg">
            <div>
              <p className="text-sm text-gray-600">Parcela Normal (Price)</p>
              <p className="text-xl font-bold text-indigo-900">
                R$ {calcularPMT(valorFinanciado, taxaJuros, prazo).toFixed(2)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Total de Juros</p>
              <p className="text-xl font-bold text-red-600">
                R$ {totais.totalJuros.toFixed(2)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Total Pago</p>
              <p className="text-xl font-bold text-gray-900">
                R$ {totais.totalPago.toFixed(2)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Parcelas Restantes</p>
              <p className="text-xl font-bold text-indigo-900">
                {tabela.length}
              </p>
            </div>
          </div>

          <button
            onClick={exportarCSV}
            className="mt-4 flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
          >
            <Download size={20} />
            Exportar para CSV
          </button>
        </div>

        <div className="bg-white rounded-lg shadow-xl overflow-hidden">
          <div className="overflow-x-auto max-h-[600px] overflow-y-auto">
            <table className="w-full">
              <thead className="bg-indigo-900 text-white sticky top-0">
                <tr>
                  <th className="px-4 py-3 text-left">Parcela</th>
                  <th className="px-4 py-3 text-right">Saldo Inicial</th>
                  <th className="px-4 py-3 text-right">Juros</th>
                  <th className="px-4 py-3 text-right">Amortização</th>
                  <th className="px-4 py-3 text-right">Parcela Normal</th>
                  <th className="px-4 py-3 text-right">Amortização Extra</th>
                  <th className="px-4 py-3 text-right">Parcela Paga</th>
                  <th className="px-4 py-3 text-right">Saldo Final</th>
                </tr>
              </thead>
              <tbody>
                {tabela.map((parcela) => (
                  <tr 
                    key={parcela.numero} 
                    className={`border-b hover:bg-indigo-50 ${parcela.amortizacaoExtra > 0 ? 'bg-green-50' : ''}`}
                  >
                    <td className="px-4 py-3 font-semibold">{parcela.numero}</td>
                    <td className="px-4 py-3 text-right">R$ {parcela.saldoInicial.toFixed(2)}</td>
                    <td className="px-4 py-3 text-right text-red-600">R$ {parcela.juros.toFixed(2)}</td>
                    <td className="px-4 py-3 text-right text-blue-600">R$ {parcela.amortizacao.toFixed(2)}</td>
                    <td className="px-4 py-3 text-right">R$ {parcela.parcelaNormal.toFixed(2)}</td>
                    <td className="px-4 py-3">
                      <input
                        type="number"
                        step="0.01"
                        placeholder="0.00"
                        value={amortizacoes[parcela.numero] || ''}
                        onChange={(e) => handleAmortizacaoChange(parcela.numero, e.target.value)}
                        className="w-24 px-2 py-1 text-right border border-gray-300 rounded focus:ring-2 focus:ring-green-500 focus:border-transparent"
                      />
                    </td>
                    <td className="px-4 py-3 text-right font-semibold text-indigo-900">
                      R$ {parcela.parcelaPaga.toFixed(2)}
                    </td>
                    <td className="px-4 py-3 text-right font-semibold">
                      R$ {parcela.saldoFinal.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="mt-6 bg-blue-50 border-l-4 border-blue-500 p-4 rounded">
          <p className="text-sm text-gray-700">
            <strong>Como usar:</strong> Digite valores extras na coluna "Amortização Extra" para simular pagamentos maiores. 
            A tabela recalcula automaticamente, reduzindo o prazo e os juros totais. Parcelas com amortizações extras ficam destacadas em verde.
          </p>
        </div>
      </div>
    </div>
  );
};

export default FinanciamentoPrice;