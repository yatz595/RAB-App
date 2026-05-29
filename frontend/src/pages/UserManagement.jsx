import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { API, useAuth } from '@/contexts/AuthContext';
import { Users, Trash2, Shield } from 'lucide-react';

const UserManagement = () => {
  const { user: currentUser } = useAuth();
  const [users, setUsers] = useState([]);

  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    try {
      const res = await axios.get(`${API}/auth/users`);
      setUsers(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const updateRole = async (userId, newRole) => {
    try {
      await axios.put(`${API}/auth/users/${userId}/role`, { role: newRole });
      loadUsers();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error');
    }
  };

  const deleteUser = async (userId) => {
    if (!window.confirm('Hapus user ini?')) return;
    try {
      await axios.delete(`${API}/auth/users/${userId}`);
      loadUsers();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error');
    }
  };

  return (
    <div className="p-8 animate-fade-in" data-testid="user-management-page">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-1">Manajemen User</h1>
        <p className="text-gray-500">Kelola pengguna dan hak akses sistem</p>
      </div>

      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <Users size={20} className="text-blue-600" />
          <h2 className="text-lg font-bold">Daftar Pengguna ({users.length})</h2>
        </div>

        <div className="table-container">
          <table className="excel-table">
            <thead>
              <tr>
                <th style={{ width: 50 }}>No</th>
                <th>Nama</th>
                <th>Email</th>
                <th style={{ width: 200 }}>Role</th>
                <th style={{ width: 120 }}>Aksi</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u, idx) => (
                <tr key={u.id}>
                  <td className="text-center">{idx + 1}</td>
                  <td className="font-medium">{u.nama}</td>
                  <td>{u.email}</td>
                  <td>
                    <select
                      className="form-input text-sm py-1"
                      value={u.role}
                      onChange={(e) => updateRole(u.id, e.target.value)}
                      disabled={u.id === currentUser?.id}
                      data-testid={`role-select-${u.id}`}
                    >
                      <option value="admin">Admin</option>
                      <option value="project_manager">Project Manager</option>
                      <option value="estimator">Estimator</option>
                      <option value="viewer">Viewer</option>
                    </select>
                  </td>
                  <td className="text-center">
                    {u.id !== currentUser?.id && (
                      <button
                        onClick={() => deleteUser(u.id)}
                        className="text-red-600 hover:text-red-800"
                        data-testid={`delete-user-${u.id}`}
                      >
                        <Trash2 size={14} />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-4 p-3 bg-blue-50 rounded-md text-sm text-blue-900">
          <Shield size={16} className="inline mr-2" />
          <strong>Role Permissions:</strong>
          <ul className="ml-6 mt-1 list-disc">
            <li><strong>Admin:</strong> Full access termasuk Master Data & User Management</li>
            <li><strong>Project Manager:</strong> Buat & kelola proyek</li>
            <li><strong>Estimator:</strong> Input volume & RAB</li>
            <li><strong>Viewer:</strong> Hanya melihat data (read-only)</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default UserManagement;
