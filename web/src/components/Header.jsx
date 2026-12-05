import React, { useState } from 'react'
import './Header.css'
import ChangePassword from './ChangePassword'

function Header({ activeTab, setActiveTab, onRefresh, loading, stats, username, onLogout }) {
  const [showPasswordModal, setShowPasswordModal] = useState(false)

  const tabs = [
    { id: 'dashboard', label: 'Дашборд', icon: '📊' },
    { id: 'monitors', label: 'Мониторы', icon: '🔍' },
    { id: 'checks', label: 'Проверки', icon: '📋' },
    { id: 'alerts', label: 'Алерты', icon: '🔔' },
  ]

  return (
    <header className="header">
      <div className="header-inner">
        <div className="logo">
          <div className="logo-icon">🛡</div>
          <span>AppMonitor</span>
        </div>
        <nav className="nav">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              className={`nav-btn ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.icon} {tab.label}
              {tab.id === 'alerts' && stats?.monitors_down > 0 && (
                <span className="badge">{stats.monitors_down}</span>
              )}
            </button>
          ))}
        </nav>
        <div className="header-actions">
          <span className="user-name">👤 {username}</span>
          <button className="change-password-btn" onClick={() => setShowPasswordModal(true)}>
            🔑
          </button>
          <div className="status-indicator" title="Сервер активен" />
          <button className="refresh-btn" onClick={onRefresh} disabled={loading}>
            {loading ? '⏳' : '🔄'} Обновить
          </button>
          <button className="logout-btn" onClick={onLogout}>
            Выход
          </button>
        </div>
      </div>

      {showPasswordModal && (
        <ChangePassword onClose={() => setShowPasswordModal(false)} />
      )}
    </header>
  )
}

export default Header
