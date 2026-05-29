import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { API } from '@/contexts/AuthContext';
import { Plus, Trash2, Save, FolderPlus } from 'lucide-react';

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

const VolumeTab = ({ projectId, canEdit }) => {
  const [volumes, setVolumes] = useState([]);
  const [activeCategory, setActiveCategory] = useState(DEFAULT_CATEGORIES[0]);
  const [items, setItems] = useState([]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadVolumes();
  }, [projectId]);

  useEffect(() => {
    loadCategoryItems();
  }, [activeCategory, volumes]);

  const loadVolumes = async () => {
    try {
      const res = await axios.get(`${API}/projects/${projectId}/volume`);
      setVolumes(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const loadCategoryItems = () => {
    const existing = volumes.find(v => v.kategori === activeCategory);
    if (existing) {
      setItems(existing.items);
    } else {
      setItems([createEmptyItem()]);
    }
  };

  const createEmptyItem = () => ({
    item_pekerjaan: '',
    panjang: 0,
    lebar: 0,
    tinggi: 0,
    jumlah: 0,
    satuan: 'm3',
    volume: 0,
    keterangan: ''
  });

  const calculateVolume = (item) => {
    const { panjang, lebar, tinggi, jumlah } = item;
    // If jumlah is provided, multiply that with calculated dimensions
    let baseVolume = 0;
    if (panjang > 0 && lebar > 0 && tinggi > 0) {
      baseVolume = panjang * lebar * tinggi;
    } else if (panjang > 0 && lebar > 0) {
      baseVolume = panjang * lebar;
    } else if (panjang > 0) {
      baseVolume = panjang;
    }
    
    const multiplier = jumlah > 0 ? jumlah : 1;
    return parseFloat((baseVolume * multiplier).toFixed(4));
  };

  const updateItem = (idx, field, value) => {
    const newItems = [...items];
    if (['panjang', 'lebar', 'tinggi', 'jumlah'].includes(field)) {
      newItems[idx][field] = parseFloat(value) || 0;
    } else {
      newItems[idx][field] = value;
    }
    // Auto-calculate volume
    newItems[idx].volume = calculateVolume(newItems[idx]);
    setItems(newItems);
  };

  const addRow = () => {
    setItems([...items, createEmptyItem()]);
  };

  const deleteRow = (idx) => {
    if (items.length === 1) {
      setItems([createEmptyItem()]);
    } else {
      setItems(items.filter((_, i) => i !== idx));
    }
  };

  const saveVolume = async () => {
    setSaving(true);
    try {
      // Filter empty items
      const validItems = items.filter(i => i.item_pekerjaan.trim() !== '');
      
      if (validItems.length === 0) {
        alert('Harap isi minimal satu item pekerjaan');
        setSaving(false);
        return;
      }

      await axios.post(`${API}/projects/${projectId}/volume`, {
        kategori: activeCategory,
        items: validItems
      });
      
      await loadVolumes();
      alert('Volume berhasil disimpan!');
    } catch (err) {
      alert('Error: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const getTotalForCategory = (kategori) => {
    const vol = volumes.find(v => v.kategori === kategori);
    if (!vol) return 0;
    return vol.items.length;
  };

  return (
    <div className="grid grid-cols-12 gap-4">
      {/* Categories sidebar */}
      <div className="col-span-3">
        <div className="card sticky top-32">
          <h3 className="font-bold mb-3 text-gray-700">Kategori Pekerjaan</h3>
          <div className="space-y-1 max-h-[600px] overflow-y-auto">
            {DEFAULT_CATEGORIES.map((cat) => {
              const count = getTotalForCategory(cat);
              return (
                <button
                  key={cat}
                  onClick={() => setActiveCategory(cat)}
                  className={`w-full text-left px-3 py-2 rounded-md text-sm transition-colors ${
                    activeCategory === cat
                      ? 'bg-blue-600 text-white'
                      : 'hover:bg-gray-100 text-gray-700'
                  }`}
                  data-testid={`category-${cat.replace(/\s/g, '-')}`}
                >
                  <div className="flex items-center justify-between">
                    <span className="truncate text-xs">{cat}</span>
                    {count > 0 && (
                      <span className={`text-xs px-1.5 py-0.5 rounded-full ml-1 ${
                        activeCategory === cat ? 'bg-white text-blue-600' : 'bg-blue-100 text-blue-600'
                      }`}>
                        {count}
                      </span>
                    )}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Volume table */}
      <div className="col-span-9">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-gray-800">{activeCategory}</h2>
            {canEdit && (
              <div className="flex gap-2">
                <button onClick={addRow} className="btn btn-secondary text-sm" data-testid="add-volume-row">
                  <Plus size={14} /> Tambah Baris
                </button>
                <button onClick={saveVolume} className="btn btn-primary text-sm" disabled={saving} data-testid="save-volume-btn">
                  <Save size={14} /> {saving ? 'Menyimpan...' : 'Simpan'}
                </button>
              </div>
            )}
          </div>

          <div className="table-container">
            <table className="excel-table" data-testid="volume-table">
              <thead>
                <tr>
                  <th style={{ width: 40 }}>No</th>
                  <th>Item Pekerjaan</th>
                  <th style={{ width: 80 }}>Panjang</th>
                  <th style={{ width: 80 }}>Lebar</th>
                  <th style={{ width: 80 }}>Tinggi</th>
                  <th style={{ width: 80 }}>Jumlah</th>
                  <th style={{ width: 70 }}>Satuan</th>
                  <th style={{ width: 100 }}>Volume</th>
                  <th>Keterangan</th>
                  {canEdit && <th style={{ width: 40 }}></th>}
                </tr>
              </thead>
              <tbody>
                {items.map((item, idx) => (
                  <tr key={idx}>
                    <td className="text-center">{idx + 1}</td>
                    <td>
                      <input
                        type="text"
                        className="excel-input"
                        value={item.item_pekerjaan}
                        onChange={(e) => updateItem(idx, 'item_pekerjaan', e.target.value)}
                        disabled={!canEdit}
                        placeholder="Nama pekerjaan..."
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.01"
                        className="excel-input text-right"
                        value={item.panjang || ''}
                        onChange={(e) => updateItem(idx, 'panjang', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.01"
                        className="excel-input text-right"
                        value={item.lebar || ''}
                        onChange={(e) => updateItem(idx, 'lebar', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.01"
                        className="excel-input text-right"
                        value={item.tinggi || ''}
                        onChange={(e) => updateItem(idx, 'tinggi', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        step="0.01"
                        className="excel-input text-right"
                        value={item.jumlah || ''}
                        onChange={(e) => updateItem(idx, 'jumlah', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    <td>
                      <select
                        className="excel-input"
                        value={item.satuan}
                        onChange={(e) => updateItem(idx, 'satuan', e.target.value)}
                        disabled={!canEdit}
                      >
                        <option value="m">m</option>
                        <option value="m2">m²</option>
                        <option value="m3">m³</option>
                        <option value="kg">kg</option>
                        <option value="bh">bh</option>
                        <option value="ls">Ls</option>
                        <option value="set">set</option>
                        <option value="ttk">ttk</option>
                      </select>
                    </td>
                    <td className="text-right font-bold bg-yellow-50">
                      {item.volume.toFixed(4)}
                    </td>
                    <td>
                      <input
                        type="text"
                        className="excel-input"
                        value={item.keterangan}
                        onChange={(e) => updateItem(idx, 'keterangan', e.target.value)}
                        disabled={!canEdit}
                      />
                    </td>
                    {canEdit && (
                      <td className="text-center">
                        <button
                          onClick={() => deleteRow(idx)}
                          className="text-red-600 hover:text-red-800"
                          data-testid={`delete-volume-row-${idx}`}
                        >
                          <Trash2 size={14} />
                        </button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="mt-4 p-3 bg-blue-50 rounded-md text-sm text-blue-900">
            💡 <strong>Tip:</strong> Volume otomatis dihitung dari Panjang × Lebar × Tinggi (× Jumlah jika ada). Isi sesuai kebutuhan saja.
          </div>
        </div>
      </div>
    </div>
  );
};

export default VolumeTab;
