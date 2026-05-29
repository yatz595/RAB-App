import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { API } from '@/contexts/AuthContext';
import { PieChart, BarChart3 } from 'lucide-react';

const RekapitulasiTab = ({ projectId }) => {
  const [rekap, setRekap] = useState(null);

  useEffect(() => {
    loadRekap();
  }, [projectId]);

  const loadRekap = async () => {
    try {
      const res = await axios.get(`${API}/projects/${projectId}/rekapitulasi`);
      setRekap(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const formatRupiah = (val) => 'Rp ' + (val || 0).toLocaleString('id-ID', { maximumFractionDigits: 0 });

  if (!rekap) return <div>Loading...</div>;

  return (
    <div className="space-y-6" data-testid="rekapitulasi-tab">
      {/* Summary Cards */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card border-l-4 border-blue-600">
          <div className="text-sm text-gray-500 mb-1">Subtotal RAB</div>
          <div className="text-2xl font-bold text-blue-700">{formatRupiah(rekap.total)}</div>
        </div>
        <div className="card border-l-4 border-yellow-600">
          <div className="text-sm text-gray-500 mb-1">PPN 11%</div>
          <div className="text-2xl font-bold text-yellow-700">{formatRupiah(rekap.ppn)}</div>
        </div>
        <div className="card border-l-4 border-green-600">
          <div className="text-sm text-gray-500 mb-1">Grand Total</div>
          <div className="text-2xl font-bold text-green-700">{formatRupiah(rekap.grand_total)}</div>
        </div>
      </div>

      {/* Detail Table */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <BarChart3 size={20} className="text-blue-600" />
          <h2 className="text-lg font-bold text-gray-800">Rekapitulasi Per Kategori</h2>
        </div>

        {rekap.items.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            <PieChart size={48} className="mx-auto mb-3 opacity-40" />
            <p>Belum ada data RAB. Silakan input data di tab Hitung RAB terlebih dahulu.</p>
          </div>
        ) : (
          <div className="table-container">
            <table className="excel-table" data-testid="rekap-table">
              <thead>
                <tr>
                  <th style={{ width: 50 }}>No</th>
                  <th>Uraian Pekerjaan</th>
                  <th style={{ width: 180 }}>Jumlah Harga (Rp)</th>
                  <th style={{ width: 120 }}>Persentase (%)</th>
                  <th>Progress</th>
                </tr>
              </thead>
              <tbody>
                {rekap.items.map((item, idx) => (
                  <tr key={idx}>
                    <td className="text-center">{idx + 1}</td>
                    <td className="font-medium">{item.kategori}</td>
                    <td className="text-right font-semibold">{formatRupiah(item.subtotal)}</td>
                    <td className="text-right">{item.persentase}%</td>
                    <td>
                      <div className="flex items-center gap-2">
                        <div className="flex-1 bg-gray-200 rounded-full h-2 overflow-hidden">
                          <div
                            className="bg-blue-600 h-full rounded-full transition-all"
                            style={{ width: `${item.persentase}%` }}
                          ></div>
                        </div>
                        <span className="text-xs text-gray-500 w-12 text-right">{item.persentase.toFixed(1)}%</span>
                      </div>
                    </td>
                  </tr>
                ))}
                <tr className="subtotal-row">
                  <td colSpan={2} className="text-right">Subtotal</td>
                  <td className="text-right">{formatRupiah(rekap.total)}</td>
                  <td className="text-right">100%</td>
                  <td></td>
                </tr>
                <tr className="subtotal-row">
                  <td colSpan={2} className="text-right">PPN 11%</td>
                  <td className="text-right">{formatRupiah(rekap.ppn)}</td>
                  <td colSpan={2}></td>
                </tr>
                <tr className="total-row">
                  <td colSpan={2} className="text-right">GRAND TOTAL</td>
                  <td className="text-right">{formatRupiah(rekap.grand_total)}</td>
                  <td colSpan={2}></td>
                </tr>
              </tbody>
            </table>
          </div>
        )}

        <div className="mt-4 text-sm text-gray-500">
          <p>📝 Rekapitulasi otomatis dihitung berdasarkan input dari Hitung RAB. PPN sebesar 11%.</p>
        </div>
      </div>
    </div>
  );
};

export default RekapitulasiTab;
