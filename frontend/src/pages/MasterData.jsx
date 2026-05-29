import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { API, useAuth } from '@/contexts/AuthContext';
import { Plus, Edit, Trash2, Search, X, Save, Filter } from 'lucide-react';

const MasterData = () => {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState('bahan');
  const [data, setData] = useState([]);
  const [search, setSearch] = useState('');
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [form, setForm] = useState({});
  const [page, setPage] = useState(1);
  const itemsPerPage = 50;

  useEffect(() => {
    loadData();
    if (activeTab === 'hsp') loadCategories();
  }, [activeTab, search, selectedCategory]);

  const loadData = async () => {
    setLoading(true);
    try {
      let url = `${API}/master/${activeTab}?limit=2000`;
      if (search) url += `&search=${encodeURIComponent(search)}`;
      if (activeTab === 'hsp' && selectedCategory) url += `&kategori=${encodeURIComponent(selectedCategory)}`;
      const res = await axios.get(url);
      setData(res.data);
      setPage(1);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadCategories = async () => {
    try {
      const res = await axios.get(`${API}/master/hsp/categories`);
      setCategories(res.data.categories);
    } catch (err) {
      console.error(err);
    }
  };

  const openModal = (item = null) => {
    setEditingItem(item);
    if (item) {
      setForm({ ...item });
    } else {
      if (activeTab === 'bahan') {
        setForm({ nama: '', satuan: '', harga: 0, keterangan: '' });
      } else if (activeTab === 'upah') {
        setForm({ kode: '', jabatan: '', satuan: 'OH', harga: 0 });
      } else {
        setForm({ kode: '', jenis_pekerjaan: '', satuan: '', harga: 0, kategori: '' });
      }
    }
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingItem) {
        await axios.put(`${API}/master/${activeTab}/${editingItem.id}`, form);
      } else {
        await axios.post(`${API}/master/${activeTab}`, form);
      }
      setShowModal(false);
      loadData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error');
    }
  };

  const handleDelete = async (item) => {
    if (!window.confirm('Hapus item ini?')) return;
    try {
      await axios.delete(`${API}/master/${activeTab}/${item.id}`);
      loadData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error');
    }
  };

  const formatRupiah = (val) => 'Rp ' + (val || 0).toLocaleString('id-ID', { maximumFractionDigits: 0 });
  const canEdit = user?.role === 'admin';

  // Pagination
  const totalPages = Math.ceil(data.length / itemsPerPage);
  const paginatedData = data.slice((page - 1) * itemsPerPage, page * itemsPerPage);

  const tabs = [
    { id: 'bahan', label: 'Master Bahan', count: 370 },
    { id: 'upah', label: 'Master Upah', count: 36 },
    { id: 'hsp', label: 'Harga Satuan Pekerjaan', count: 417 },
  ];

  return (
    <div className="p-8 animate-fade-in" data-testid="master-data-page">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-1">Master Data</h1>
        <p className="text-gray-500">Kelola data harga bahan, upah, dan harga satuan pekerjaan</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-4 border-b border-gray-200">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => { setActiveTab(tab.id); setSearch(''); setSelectedCategory(''); }}
            className={`px-5 py-3 text-sm font-medium transition-colors border-b-2 ${
              activeTab === tab.id
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
            data-testid={`master-tab-${tab.id}`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="card">
        {/* Toolbar */}
        <div className="flex items-center gap-3 mb-4">
          <div className="relative flex-1">
            <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Cari..."
              className="form-input pl-10"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              data-testid="search-input"
            />
          </div>

          {activeTab === 'hsp' && (
            <select
              className="form-input"
              style={{ width: 300 }}
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
            >
              <option value="">Semua Kategori</option>
              {categories.map((cat) => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
          )}

          {canEdit && (
            <button onClick={() => openModal()} className="btn btn-primary" data-testid="add-master-btn">
              <Plus size={16} /> Tambah
            </button>
          )}
        </div>

        <div className="text-sm text-gray-500 mb-2">
          Total: <strong>{data.length}</strong> data
          {loading && <span className="ml-2">Loading...</span>}
        </div>

        {/* Tables */}
        <div className="table-container">
          {activeTab === 'bahan' && (
            <table className="excel-table">
              <thead>
                <tr>
                  <th style={{ width: 50 }}>No</th>
                  <th>Nama Bahan</th>
                  <th style={{ width: 100 }}>Satuan</th>
                  <th style={{ width: 150 }}>Harga</th>
                  <th>Keterangan</th>
                  {canEdit && <th style={{ width: 100 }}>Aksi</th>}
                </tr>
              </thead>
              <tbody>
                {paginatedData.map((item, idx) => (
                  <tr key={item.id || idx}>
                    <td className="text-center">{(page - 1) * itemsPerPage + idx + 1}</td>
                    <td>{item.nama}</td>
                    <td className="text-center">{item.satuan}</td>
                    <td className="text-right font-semibold">{formatRupiah(item.harga)}</td>
                    <td className="text-xs text-gray-500">{item.keterangan}</td>
                    {canEdit && (
                      <td>
                        <div className="flex gap-1 justify-center">
                          <button onClick={() => openModal(item)} className="text-blue-600 hover:text-blue-800 p-1">
                            <Edit size={14} />
                          </button>
                          <button onClick={() => handleDelete(item)} className="text-red-600 hover:text-red-800 p-1">
                            <Trash2 size={14} />
                          </button>
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {activeTab === 'upah' && (
            <table className="excel-table">
              <thead>
                <tr>
                  <th style={{ width: 50 }}>No</th>
                  <th style={{ width: 100 }}>Kode</th>
                  <th>Jabatan</th>
                  <th style={{ width: 100 }}>Satuan</th>
                  <th style={{ width: 150 }}>Harga</th>
                  {canEdit && <th style={{ width: 100 }}>Aksi</th>}
                </tr>
              </thead>
              <tbody>
                {paginatedData.map((item, idx) => (
                  <tr key={item.id || idx}>
                    <td className="text-center">{(page - 1) * itemsPerPage + idx + 1}</td>
                    <td className="text-center font-mono text-xs">{item.kode}</td>
                    <td>{item.jabatan}</td>
                    <td className="text-center">{item.satuan}</td>
                    <td className="text-right font-semibold">{formatRupiah(item.harga)}</td>
                    {canEdit && (
                      <td>
                        <div className="flex gap-1 justify-center">
                          <button onClick={() => openModal(item)} className="text-blue-600 hover:text-blue-800 p-1">
                            <Edit size={14} />
                          </button>
                          <button onClick={() => handleDelete(item)} className="text-red-600 hover:text-red-800 p-1">
                            <Trash2 size={14} />
                          </button>
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {activeTab === 'hsp' && (
            <table className="excel-table">
              <thead>
                <tr>
                  <th style={{ width: 50 }}>No</th>
                  <th style={{ width: 110 }}>Kode</th>
                  <th>Jenis Pekerjaan</th>
                  <th style={{ width: 70 }}>Sat</th>
                  <th style={{ width: 150 }}>Harga</th>
                  <th style={{ width: 200 }}>Kategori</th>
                  {canEdit && <th style={{ width: 100 }}>Aksi</th>}
                </tr>
              </thead>
              <tbody>
                {paginatedData.map((item, idx) => (
                  <tr key={item.id || idx}>
                    <td className="text-center">{(page - 1) * itemsPerPage + idx + 1}</td>
                    <td className="text-xs font-mono">{item.kode}</td>
                    <td className="text-xs">{item.jenis_pekerjaan}</td>
                    <td className="text-center">{item.satuan}</td>
                    <td className="text-right font-semibold">{formatRupiah(item.harga)}</td>
                    <td className="text-xs text-gray-600">{item.kategori}</td>
                    {canEdit && (
                      <td>
                        <div className="flex gap-1 justify-center">
                          <button onClick={() => openModal(item)} className="text-blue-600 hover:text-blue-800 p-1">
                            <Edit size={14} />
                          </button>
                          <button onClick={() => handleDelete(item)} className="text-red-600 hover:text-red-800 p-1">
                            <Trash2 size={14} />
                          </button>
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between mt-4">
            <div className="text-sm text-gray-500">
              Halaman {page} dari {totalPages}
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                className="btn btn-secondary text-xs"
              >
                Prev
              </button>
              <button
                onClick={() => setPage(Math.min(totalPages, page + 1))}
                disabled={page === totalPages}
                className="btn btn-secondary text-xs"
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold">{editingItem ? 'Edit' : 'Tambah'} {activeTab === 'bahan' ? 'Bahan' : activeTab === 'upah' ? 'Upah' : 'HSP'}</h2>
              <button onClick={() => setShowModal(false)} className="text-gray-500"><X size={20} /></button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-3">
              {activeTab === 'bahan' && (
                <>
                  <div><label className="form-label">Nama Bahan *</label><input className="form-input" value={form.nama || ''} onChange={(e) => setForm({...form, nama: e.target.value})} required /></div>
                  <div><label className="form-label">Satuan *</label><input className="form-input" value={form.satuan || ''} onChange={(e) => setForm({...form, satuan: e.target.value})} required /></div>
                  <div><label className="form-label">Harga (Rp) *</label><input type="number" className="form-input" value={form.harga || 0} onChange={(e) => setForm({...form, harga: parseFloat(e.target.value) || 0})} required /></div>
                  <div><label className="form-label">Keterangan</label><input className="form-input" value={form.keterangan || ''} onChange={(e) => setForm({...form, keterangan: e.target.value})} /></div>
                </>
              )}
              {activeTab === 'upah' && (
                <>
                  <div><label className="form-label">Kode *</label><input className="form-input" value={form.kode || ''} onChange={(e) => setForm({...form, kode: e.target.value})} required /></div>
                  <div><label className="form-label">Jabatan *</label><input className="form-input" value={form.jabatan || ''} onChange={(e) => setForm({...form, jabatan: e.target.value})} required /></div>
                  <div><label className="form-label">Satuan *</label><input className="form-input" value={form.satuan || 'OH'} onChange={(e) => setForm({...form, satuan: e.target.value})} required /></div>
                  <div><label className="form-label">Harga (Rp) *</label><input type="number" className="form-input" value={form.harga || 0} onChange={(e) => setForm({...form, harga: parseFloat(e.target.value) || 0})} required /></div>
                </>
              )}
              {activeTab === 'hsp' && (
                <>
                  <div><label className="form-label">Kode *</label><input className="form-input" value={form.kode || ''} onChange={(e) => setForm({...form, kode: e.target.value})} required /></div>
                  <div><label className="form-label">Jenis Pekerjaan *</label><textarea className="form-input" rows={2} value={form.jenis_pekerjaan || ''} onChange={(e) => setForm({...form, jenis_pekerjaan: e.target.value})} required /></div>
                  <div className="grid grid-cols-2 gap-3">
                    <div><label className="form-label">Satuan *</label><input className="form-input" value={form.satuan || ''} onChange={(e) => setForm({...form, satuan: e.target.value})} required /></div>
                    <div><label className="form-label">Harga (Rp) *</label><input type="number" className="form-input" value={form.harga || 0} onChange={(e) => setForm({...form, harga: parseFloat(e.target.value) || 0})} required /></div>
                  </div>
                  <div>
                    <label className="form-label">Kategori *</label>
                    <select className="form-input" value={form.kategori || ''} onChange={(e) => setForm({...form, kategori: e.target.value})} required>
                      <option value="">Pilih...</option>
                      {categories.map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                  </div>
                </>
              )}

              <div className="flex gap-2 pt-3">
                <button type="submit" className="btn btn-primary flex-1 justify-center"><Save size={14} /> Simpan</button>
                <button type="button" onClick={() => setShowModal(false)} className="btn btn-secondary flex-1 justify-center">Batal</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default MasterData;
