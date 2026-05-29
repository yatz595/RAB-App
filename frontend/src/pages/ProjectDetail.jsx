import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useParams, useNavigate } from 'react-router-dom';
import { API, useAuth } from '@/contexts/AuthContext';
import { ArrowLeft, FileSpreadsheet, FileText, Save } from 'lucide-react';
import VolumeTab from '@/components/project/VolumeTab';
import RABTab from '@/components/project/RABTab';
import RekapitulasiTab from '@/components/project/RekapitulasiTab';

const ProjectDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [project, setProject] = useState(null);
  const [activeTab, setActiveTab] = useState('volume');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProject();
  }, [id]);

  const loadProject = async () => {
    try {
      const res = await axios.get(`${API}/projects/${id}`);
      setProject(res.data);
    } catch (err) {
      console.error(err);
      navigate('/projects');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (format) => {
    try {
      const res = await axios.get(`${API}/projects/${id}/export/${format}`, {
        responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.download = `RAB_${project.nama_proyek.replace(/\s/g, '_')}.${format === 'excel' ? 'xlsx' : 'pdf'}`;
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      alert('Error exporting: ' + (err.response?.data?.detail || err.message));
    }
  };

  if (loading) {
    return <div className="p-8">Loading...</div>;
  }

  if (!project) {
    return <div className="p-8">Project not found</div>;
  }

  const tabs = [
    { id: 'volume', label: 'Hitung Volume', icon: '📐' },
    { id: 'rab', label: 'Hitung RAB', icon: '💰' },
    { id: 'rekapitulasi', label: 'Rekapitulasi', icon: '📊' },
  ];

  return (
    <div className="animate-fade-in" data-testid="project-detail-page">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4 sticky top-0 z-20">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/projects')}
              className="text-gray-500 hover:text-gray-700"
              data-testid="back-to-projects"
            >
              <ArrowLeft size={24} />
            </button>
            <div>
              <h1 className="text-2xl font-bold text-gray-800">{project.nama_proyek}</h1>
              <p className="text-sm text-gray-500">
                {project.lokasi} • {project.pemilik}
              </p>
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => handleExport('excel')}
              className="btn btn-success"
              data-testid="export-excel-btn"
            >
              <FileSpreadsheet size={16} /> Excel
            </button>
            <button
              onClick={() => handleExport('pdf')}
              className="btn btn-danger"
              data-testid="export-pdf-btn"
            >
              <FileText size={16} /> PDF
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mt-4 border-b border-gray-200 -mb-4">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-5 py-3 text-sm font-medium transition-colors border-b-2 ${
                activeTab === tab.id
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
              data-testid={`tab-${tab.id}`}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      <div className="p-8">
        {activeTab === 'volume' && <VolumeTab projectId={id} canEdit={user?.role !== 'viewer'} />}
        {activeTab === 'rab' && <RABTab projectId={id} canEdit={user?.role !== 'viewer'} />}
        {activeTab === 'rekapitulasi' && <RekapitulasiTab projectId={id} />}
      </div>
    </div>
  );
};

export default ProjectDetail;
