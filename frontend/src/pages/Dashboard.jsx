import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { API, useAuth } from '@/contexts/AuthContext';
import { FolderKanban, Plus, TrendingUp, Calculator, Building2 } from 'lucide-react';

const Dashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [stats, setStats] = useState({ bahan: 0, upah: 0, hsp: 0 });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [projRes, bahanRes, upahRes, hspRes] = await Promise.all([
        axios.get(`${API}/projects`),
        axios.get(`${API}/master/bahan?limit=10000`),
        axios.get(`${API}/master/upah?limit=10000`),
        axios.get(`${API}/master/hsp?limit=10000`)
      ]);
      setProjects(projRes.data);
      setStats({
        bahan: bahanRes.data.length,
        upah: upahRes.data.length,
        hsp: hspRes.data.length
      });
    } catch (err) {
      console.error(err);
    }
  };

  const formatRupiah = (val) => {
    return 'Rp ' + (val || 0).toLocaleString('id-ID');
  };

  return (
    <div className="p-8 animate-fade-in" data-testid="dashboard-page">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-1">Dashboard</h1>
        <p className="text-gray-500">Selamat datang, <strong>{user?.nama}</strong>!</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="card border-l-4 border-blue-600">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-gray-500 mb-1">Total Proyek</div>
              <div className="text-3xl font-bold text-gray-800">{projects.length}</div>
            </div>
            <FolderKanban size={36} className="text-blue-600" />
          </div>
        </div>
        <div className="card border-l-4 border-green-600">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-gray-500 mb-1">Master Bahan</div>
              <div className="text-3xl font-bold text-gray-800">{stats.bahan}</div>
            </div>
            <Building2 size={36} className="text-green-600" />
          </div>
        </div>
        <div className="card border-l-4 border-yellow-600">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-gray-500 mb-1">Master Upah</div>
              <div className="text-3xl font-bold text-gray-800">{stats.upah}</div>
            </div>
            <TrendingUp size={36} className="text-yellow-600" />
          </div>
        </div>
        <div className="card border-l-4 border-purple-600">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-gray-500 mb-1">Harga Satuan</div>
              <div className="text-3xl font-bold text-gray-800">{stats.hsp}</div>
            </div>
            <Calculator size={36} className="text-purple-600" />
          </div>
        </div>
      </div>

      {/* Recent Projects */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-800">Proyek Terbaru</h2>
          {user?.role !== 'viewer' && (
            <button
              onClick={() => navigate('/projects')}
              className="btn btn-primary"
              data-testid="new-project-btn"
            >
              <Plus size={16} /> Proyek Baru
            </button>
          )}
        </div>

        {projects.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            <FolderKanban size={48} className="mx-auto mb-3 opacity-40" />
            <p>Belum ada proyek. Mulai dengan membuat proyek baru!</p>
          </div>
        ) : (
          <div className="table-container">
            <table className="excel-table" data-testid="projects-list-table">
              <thead>
                <tr>
                  <th>Nama Proyek</th>
                  <th>Lokasi</th>
                  <th>Pemilik</th>
                  <th>Status</th>
                  <th>Nilai Kontrak</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody>
                {projects.slice(0, 10).map((p) => (
                  <tr key={p.id}>
                    <td className="font-medium">{p.nama_proyek}</td>
                    <td>{p.lokasi}</td>
                    <td>{p.pemilik}</td>
                    <td>
                      <span className={`badge badge-${p.status}`}>{p.status}</span>
                    </td>
                    <td className="text-right">{formatRupiah(p.nilai_kontrak)}</td>
                    <td className="text-center">
                      <button
                        onClick={() => navigate(`/projects/${p.id}`)}
                        className="btn btn-secondary text-xs"
                        data-testid={`view-project-${p.id}`}
                      >
                        Buka
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
