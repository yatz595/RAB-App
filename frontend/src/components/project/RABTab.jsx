import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { API } from '@/contexts/AuthContext';
import { Plus, Trash2, Save, Search } from 'lucide-react';

const DEFAULT_CATEGORIES = [
  'I. PEKERJAAN PERSIAPAN',
  'II. PEKERJAAN GALIAN & URUGAN',
  'III. PEKERJAAN PASANGAN & PLESTERAN',
  'IV. PEKERJAAN BETON',
  'V. PEKERJAAN KAYU',
  'VI. PEKERJAAN ATAP',
  'VII. PEKERJAAN LANTAI',
  'VIII. PEKERJAAN PINTU & JENDELA',
  'IX. PEKERJAAN PLAFOND',
  'X. PEKERJAAN PENGECATAN',
  'XI. PEKERJAAN SANITASI',
  'XII. PEKERJAAN ELEKTRIKAL',
  'XIII. PEKERJAAN LAIN-LAIN'
];

const RABTab = ({ projectId, canEdit }) => {
  const [rabs, setRabs] = useState([]);
  const [volumes, setVolumes] = useState([]);
  const [hspList, setHspList] = useState([]);
  const [activeCategory, setActiveCategory] = useState(DEFAULT_CATEGORIES[0]);
  const [items, setItems] = useState([]);
  const [saving, setSaving] = useState(false);
  const [hspSearchIdx, setHspSearchIdx] = useState(null);
  const [hspSearch, setHspSearch] = useState('');

  useEffect(() => {
    loadAll();
  }, [projectId]);

  useEffect(() => {
    loadCategoryItems();
  }, [activeCategory, rabs, volumes]);

  const loadAll = async () => {
    try {
      const [rabRes, volRes, hspRes] = await Promise.all([
        axios.get(`${API}/projects/${projectId}/rab`),
        axios.get(`${API}/projects/${projectId}/volume`),
        axios.get(`${API}/master/hsp?limit=2000`)
      ]);
      setRabs(rabRes.data);
      setVolumes(volRes.data);
      setHspList(hspRes.data);
    } catch (err) {
      console.error(err);
    }
  };

  const loadCategoryItems = () => {
    const existing = rabs.find(r => r.kategori === activeCategory);
    if (existing) {
      setItems(existing.items);
    } else {
      // Auto-generate from volume calculations
      const volData = volumes.find(v => v.kategori === activeCategory);
      if (volData && volData.items.length > 0) {
        const autoItems = volData.items.map((vi, idx) => ({
          no: idx + 1,
          item_pekerjaan: vi.item_pekerjaan,
          uraian: '',
          kode_analisa: '',
          satuan: vi.satuan,
          volume: vi.volume,
          harga_satuan: 0,
          jumlah_harga: 0
        }));
        setItems(autoItems);
      } else {
        setItems([createEmptyItem(1)]);
      }
    }
  };

  const createEmptyItem = (no) => ({
    no: no,
    item_pekerjaan: '',
    uraian: '',
    kode_analisa: '',
    satuan: 'm3',
    volume: 0,
    harga_satuan: 0,
    jumlah_harga: 0
  });

  const updateItem = (idx, field, value) => {
    const newItems = [...items];
    if (['volume', 'harga_satuan'].includes(field)) {
      newItems[idx][field] = parseFloat(value) || 0;
    } else {
      newItems[idx][field] = value;
    }
    // Auto-calculate jumlah_harga
    newItems[idx].jumlah_harga = newItems[idx].volume * newItems[idx].harga_satuan;
    setItems(newItems);
  };

  const selectHSP = (idx, hsp) => {
    const newItems = [...items];
    newItems[idx].uraian = hsp.jenis_pekerjaan;
    newItems[idx].kode_analisa = hsp.kode;
    newItems[idx].satuan = hsp.satuan;
    newItems[idx].harga_satuan = hsp.harga;
    newItems[idx].jumlah_harga = newItems[idx].volume * hsp.harga;
    setItems(newItems);
    setHspSearchIdx(null);
    setHspSearch('');
  };

  const addRow = () => {
    setItems([...items, createEmptyItem(items.length + 1)]);
  };

  const deleteRow = (idx) => {
    if (items.length === 1) {
      setItems([createEmptyItem(1)]);
    } else {
      setItems(items.filter((_, i) => i !== idx).map((it, i) => ({ ...it, no: i + 1 })));
    }
  };

  const saveRAB = async () => {
    setSaving(true);
    try {
      const validItems = items.filter(i => i.item_pekerjaan.trim() !== '');
      
      if (validItems.length === 0) {
        alert('Harap isi minimal satu item pekerjaan');
        setSaving(false);
        return;
      }

      await axios.post(`${API}/projects/${projectId}/rab`, {
        kategori: activeCategory,
        items: validItems
      });
      
      await loadAll();
      alert('RAB berhasil disimpan!');
    } catch (err) {
      alert('Error: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const subtotal = items.reduce((sum, i) => sum + (i.jumlah_harga || 0), 0);

  const filteredHsp = hspSearch
    ? hspList.filter(h =>
        h.jenis_pekerjaan.toLowerCase().includes(hspSearch.toLowerCase()) ||
        h.kode.toLowerCase().includes(hspSearch.toLowerCase())
      ).slice(0, 50)
    : hspList.slice(0, 50);

  const getCategoryTotal = (cat) => {
    const rab = rabs.find(r => r.kategori === cat);
    return rab?.subtotal || 0;
  };

  const formatRupiah = (val) => 'Rp ' + (val || 0).toLocaleString('id-ID', { maximumFractionDigits: 0 });

  return (
    <div className="grid grid-cols-12 gap-4">
      {/* Categories sidebar */}
      <div className="col-span-3">
        <div className="card sticky top-32">
          <h3 className="font-bold mb-3 text-gray-700">Kategori RAB</h3>
          <div className="space-y-1 max-h-[600px] overflow-y-auto">
            {DEFAULT_CATEGORIES.map((cat) => {
              const total = getCategoryTotal(cat);
              return (
                <button
                  key={cat}
                  onClick={() => setActiveCategory(cat)}
                  className={`w-full text-left px-3 py-2 rounded-md text-sm transition-colors ${
                    activeCategory === cat
                      ? 'bg-blue-600 text-white'
                      : 'hover:bg-gray-100 text-gray-700'
                  }`}
                  data-testid={`rab-category-${cat.replace(/\s/g, '-')}`}
                >
                  <div className="text-xs truncate">{cat}</div>
                  {total > 0 && (
                    <div className={`text-xs mt-1 ${activeCategory === cat ? 'text-blue-100' : 'text-gray-500'}`}>
                      {formatRupiah(total)}
                    </div>
                  )}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* RAB table */}
      <div className="col-span-9">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-gray-800">{activeCategory}</h2>
            {canEdit && (
              <div className="flex gap-2">
                <button onClick={addRow} className="btn btn-secondary text-sm">
                  <Plus size={14} /> Tambah Baris
                </button>
                <button onClick={saveRAB} className="btn btn-primary text-sm" disabled={saving} data-testid="save-rab-btn">
                  <Save size={14} /> {saving ? 'Menyimpan...' : 'Simpan'}
                </button>
              </div>
            )}
          </div>

          <div className="table-container">
            <table className="excel-table" data-testid="rab-table">
              <thead>
                <tr>
                  <th style={{ width: 40 }}>No</th>
                  <th style={{ width: 180 }}>Item Pekerjaan</th>
                  <th>Uraian (HSP)</th>
                  <th style={{ width: 100 }}>Kode</th>
                  <th style={{ width: 70 }}>Sat</th>
                  <th style={{ width: 90 }}>Volume</th>
                  <th style={{ width: 130 }}>Harga Satuan</th>
                  <th style={{ width: 140 }}>Jumlah</th>
                  {canEdit && <th style={{ width: 40 }}></th>}
                </tr>
              </thead>
              <tbody>
                {items.map((item, idx) => (
                  <tr key={idx}>
                    <td className="text-center">{item.no}</td>
                    <td>
                      <input
                        type="text"
                        className="excel-input"
                        value={item.item_pekerjaan}
                        onChange={(e) => updateItem(idx, 'item_pekerjaan', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td className="relative">
                      <div className="flex items-center gap-1">
                        <input
                          type="text"
                          className="excel-input"
                          value={item.uraian}
                          onChange={(e) => updateItem(idx, 'uraian', e.target.value)}
                          disabled={!canEdit}
                          placeholder="Pilih dari HSP..."
                          onClick={() => canEdit && setHspSearchIdx(idx)}
                        />
                        {canEdit && (
                          <button
                            type="button"
                            onClick={() => setHspSearchIdx(hspSearchIdx === idx ? null : idx)}
                            className="text-blue-600 hover:text-blue-800 p-1"
                          >
                            <Search size={14} />
                          </button>
                        )}
                      </div>
                      {hspSearchIdx === idx && (
                        <div className="absolute z-50 top-full left-0 mt-1 w-[600px] bg-white border border-gray-300 rounded-lg shadow-2xl">
                          <div className="p-2 border-b">
                            <input
                              type="text"
                              className="form-input text-sm"
                              placeholder="Cari pekerjaan..."
                              value={hspSearch}
                              onChange={(e) => setHspSearch(e.target.value)}
                              autoFocus
                            />
                          </div>
                          <div className="max-h-72 overflow-y-auto">
                            {filteredHsp.map((h) => (
                              <div
                                key={h.id || h.no}
                                onClick={() => selectHSP(idx, h)}
                                className="px-3 py-2 hover:bg-blue-50 cursor-pointer border-b text-sm"
                              >
                                <div className="font-medium text-xs text-blue-700">{h.kode}</div>
                                <div className="text-gray-800">{h.jenis_pekerjaan}</div>
                                <div className="text-xs text-gray-500">
                                  {h.satuan} • {formatRupiah(h.harga)}
                                </div>
                              </div>
                            ))}
                          </div>
                          <div className="p-2 text-right border-t">
                            <button
                              onClick={() => { setHspSearchIdx(null); setHspSearch(''); }}
                              className="text-xs text-gray-500"
                            >
                              Tutup
                            </button>
                          </div>
                        </div>
                      )}
                    </td>
                    <td>
                      <input
                        type="text"
                        className="excel-input text-xs"
                        value={item.kode_analisa}
                        onChange={(e) => updateItem(idx, 'kode_analisa', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <input
                        type="text"
                        className="excel-input text-center"
                        value={item.satuan}
                        onChange={(e) => updateItem(idx, 'satuan', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.01"
                        className="excel-input text-right"
                        value={item.volume || ''}
                        onChange={(e) => updateItem(idx, 'volume', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        className="excel-input text-right"
                        value={item.harga_satuan || ''}
                        onChange={(e) => updateItem(idx, 'harga_satuan', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td className="text-right font-bold bg-yellow-50">
                      {formatRupiah(item.jumlah_harga)}
                    </td>
                    {canEdit && (
                      <td className="text-center">
                        <button onClick={() => deleteRow(idx)} className="text-red-600 hover:text-red-800">
                          <Trash2 size={14} />
                        </button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr className="subtotal-row">
                  <td colSpan={7} className="text-right font-bold">Subtotal Kategori:</td>
                  <td className="text-right font-bold text-lg">{formatRupiah(subtotal)}</td>
                  {canEdit && <td></td>}
                </tr>
              </tfoot>
            </table>
          </div>

          <div className="mt-4 p-3 bg-blue-50 rounded-md text-sm text-blue-900">
            💡 <strong>Tip:</strong> Klik tombol 🔍 pada kolom Uraian untuk memilih dari HSP. Jumlah otomatis = Volume × Harga Satuan.
          </div>
        </div>
      </div>
    </div>
  );
};

export default RABTab;
