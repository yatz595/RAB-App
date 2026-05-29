import React, { useState } from 'react';
import { NavLink, useNavigate, Outlet } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import {
  Calculator, LayoutDashboard, FolderKanban, Database, Users,
  LogOut, ChevronLeft, ChevronRight, User
} from 'lucide-react';

const Layout = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const menuItems = [
    { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { path: '/projects', label: 'Proyek', icon: FolderKanban },
    { path: '/master-data', label: 'Master Data', icon: Database },
  ];

  if (user?.role === 'admin') {
    menuItems.push({ path: '/users', label: 'Manajemen User', icon: Users });
  }

  return (
    <div className="flex min-h-screen">
      {/* Sidebar */}
      <aside
        className="sidebar transition-all duration-300 flex flex-col"
        style={{ width: collapsed ? '70px' : '260px' }}
        data-testid="sidebar"
      >
        <div className="px-5 py-4 border-b border-blue-800/30 flex items-center justify-between">
          {!collapsed && (
            <div className="flex items-center gap-2">
              <div className="bg-yellow-400 p-2 rounded-lg text-blue-900">
                <Calculator size={20} />
              </div>
              <div>
                <div className="font-bold text-sm">RAB Otomatis</div>
                <div className="text-xs text-blue-200">V2-2025</div>
              </div>
            </div>
          )}
          {collapsed && (
            <div className="bg-yellow-400 p-2 rounded-lg text-blue-900 mx-auto">
              <Calculator size={20} />
            </div>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="text-white/70 hover:text-white"
            data-testid="sidebar-toggle"
          >
            {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
          </button>
        </div>

        <nav className="flex-1 py-4">
          {menuItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}
              data-testid={`nav-${item.path.replace('/', '')}`}
            >
              <item.icon size={20} />
              {!collapsed && <span className="text-sm font-medium">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-blue-800/30 p-3">
          {!collapsed && (
            <div className="mb-3 px-2">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center">
                  <User size={16} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-medium truncate">{user?.nama}</div>
                  <div className="text-xs text-blue-200 capitalize">{user?.role?.replace('_', ' ')}</div>
                </div>
              </div>
            </div>
          )}
          <button
            onClick={handleLogout}
            className="sidebar-item w-full text-left"
            data-testid="logout-btn"
          >
            <LogOut size={20} />
            {!collapsed && <span className="text-sm">Keluar</span>}
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 main-content overflow-x-hidden">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
