import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { API, useAuth } from '@/contexts/AuthContext';
import { Plus, Trash2, Edit, FolderKanban, X, ExternalLink } from 'lucide-react';

const Projects = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState({
    nama_proyek: '',
    lokasi: '',
    pemilik: '',
    nilai_kontrak: 0,
    tanggal_mulai: '',
    tanggal_selesai: '',
    status: 'draft'
  });

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const res = await axios.get(`${API}/projects`);
      setProjects(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const openModal = (project = null) => {
    if (project) {
      setEditingId(project.id);
      setForm({
        nama_proyek: project.nama_proyek,
        lokasi: project.lokasi,
        pemilik: project.pemilik,
        nilai_kontrak: project.nilai_kontrak || 0,
        tanggal_mulai: project.tanggal_mulai || '',
        tanggal_selesai: project.tanggal_selesai || '',
        status: project.status
      });
    } else {
      setEditingId(null);
      setForm({
        nama_proyek: '', lokasi: '', pemilik: '',
        nilai_kontrak: 0, tanggal_mulai: '', tanggal_selesai: '', status: 'draft'
      });
    }
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await axios.put(`${API}/projects/${editingId}`, form);
      } else {
        await axios.post(`${API}/projects`, form);
      }
      setShowModal(false);
      loadProjects();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error saving project');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Hapus proyek ini? Semua data perhitungan akan ikut terhapus.')) return;
    try {
      await axios.delete(`${API}/projects/${id}`);
      loadProjects();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error deleting project');
    }
  };

  const formatRupiah = (val) => 'Rp ' + (val || 0).toLocaleString('id-ID');

  const canEdit = user?.role !== 'viewer';

  return (
    <div className="p-8 animate-fade-in" data-testid="projects-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-800 mb-1">Manajemen Proyek</h1>
          <p className="text-gray-500">Kelola semua proyek RAB Anda</p>
        </div>
        {canEdit && (
          <button onClick={() => openModal()} className="btn btn-primary" data-testid="add-project-btn">
            <Plus size={16} /> Proyek Baru
          </button>
        )}
      </div>

      <div className="card">
        {projects.length === 0 ? (
          <div className="text-center py-16 text-gray-500">
            <FolderKanban size={56} className="mx-auto mb-3 opacity-40" />
            <p className="mb-4">Belum ada proyek</p>
            {canEdit && (
              <button onClick={() => openModal()} className="btn btn-primary">
                <Plus size={16} /> Buat Proyek Pertama
              </button>
            )}
          </div>
        ) : (
          <div className="table-container">
            <table className="excel-table">
              <thead>
                <tr>
                  <th style={{ width: 50 }}>No</th>
                  <th>Nama Proyek</th>
                  <th>Lokasi</th>
                  <th>Pemilik</th>
                  <th>Nilai Kontrak</th>
                  <th>Status</th>
                  <th style={{ width: 200 }}>Aksi</th>
                </tr>
              </thead>
              <tbody>
                {projects.map((p, idx) => (
                  <tr key={p.id} data-testid={`project-row-${p.id}`}>
                    <td className="text-center">{idx + 1}</td>
                    <td className="font-medium">{p.nama_proyek}</td>
                    <td>{p.lokasi}</td>
                    <td>{p.pemilik}</td>
                    <td className="text-right">{formatRupiah(p.nilai_kontrak)}</td>
                    <td className="text-center">
                      <span className={`badge badge-${p.status}`}>{p.status}</span>
                    </td>
                    <td>
                      <div className="flex gap-2 justify-center">
                        <button
                          onClick={() => navigate(`/projects/${p.id}`)}
                          className="btn btn-primary text-xs"
                          data-testid={`open-project-${p.id}`}
                        >
                          <ExternalLink size={12} /> Buka
                        </button>
                        {canEdit && (
                          <>
                            <button onClick={() => openModal(p)} className="btn btn-warning text-xs">
                              <Edit size={12} />
                            </button>
                            <button onClick={() => handleDelete(p.id)} className="btn btn-danger text-xs">
                              <Trash2 size={12} />
                            </button>
                          </>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()} data-testid="project-modal">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold">{editingId ? 'Edit Proyek' : 'Proyek Baru'}</h2>
              <button onClick={() => setShowModal(false)} className="text-gray-500 hover:text-gray-700">
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="form-label">Nama Proyek *</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.nama_proyek}
                  onChange={(e) => setForm({ ...form, nama_proyek: e.target.value })}
                  required
                  data-testid="project-nama-input"
                />
              </div>
              <div>
                <label className="form-label">Lokasi *</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.lokasi}
                  onChange={(e) => setForm({ ...form, lokasi: e.target.value })}
                  required
                  data-testid="project-lokasi-input"
                />
              </div>
              <div>
                <label className="form-label">Pemilik *</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.pemilik}
                  onChange={(e) => setForm({ ...form, pemilik: e.target.value })}
                  required
                  data-testid="project-pemilik-input"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="form-label">Tanggal Mulai</label>
                  <input
                    type="date"
                    className="form-input"
                    value={form.tanggal_mulai}
                    onChange={(e) => setForm({ ...form, tanggal_mulai: e.target.value })}
                  />
                </div>
                <div>
                  <label className="form-label">Tanggal Selesai</label>
                  <input
                    type="date"
                    className="form-input"
                    value={form.tanggal_selesai}
                    onChange={(e) => setForm({ ...form, tanggal_selesai: e.target.value })}
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="form-label">Nilai Kontrak (Rp)</label>
                  <input
                    type="number"
                    className="form-input"
                    value={form.nilai_kontrak}
                    onChange={(e) => setForm({ ...form, nilai_kontrak: parseFloat(e.target.value) || 0 })}
                  />
                </div>
                <div>
                  <label className="form-label">Status</label>
                  <select
                    className="form-input"
                    value={form.status}
                    onChange={(e) => setForm({ ...form, status: e.target.value })}
                  >
                    <option value="draft">Draft</option>
                    <option value="active">Aktif</option>
                    <option value="completed">Selesai</option>
                  </select>
                </div>
              </div>

              <div className="flex gap-3 pt-2">
                <button type="submit" className="btn btn-primary flex-1 justify-center" data-testid="save-project-btn">
                  {editingId ? 'Update' : 'Simpan'}
                </button>
                <button type="button" onClick={() => setShowModal(false)} className="btn btn-secondary flex-1 justify-center">
                  Batal
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Projects;
