import React, { useState, useEffect } from 'react'
import { getAlerts } from '../api/client'
import './AlertsPanel.css'

const STATUS_CONFIG = {
  critical: { color: 'var(--danger)', bg: 'var(--danger-bg)', icon: '🔴' },
  warning: { color: 'var(--warning)', bg: 'var(--warning-bg)', icon: '🟡' },
  recovered: { color: 'var(--success)', bg: 'var(--success-bg)', icon: '🟢' },
  info: { color: 'var(--info)', bg: 'var(--info-bg)', icon: '🔵' },
}

function AlertsPanel() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  const fetchAlerts = async () => {
    try {
      setLoading(true)
      const params = { limit: 100 }
      if (filter) params.status = filter
      const res = await getAlerts(params)
      setAlerts(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAlerts()
  }, [filter])

  return (
    <div>
      <h2 style={{ marginBottom: '20px', fontSize: '1.5rem' }}>Уведомления</h2>

      <div className="filters-bar">
        <div className="filter-group">
          <label>Статус</label>
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="">Все</option>
            <option value="critical">Critical</option>
            <option value="warning">Warning</option>
            <option value="recovered">Recovered</option>
            <option value="info">Info</option>
          </select>
        </div>
        <button className="refresh-btn" onClick={fetchAlerts}>🔄 Обновить</button>
      </div>

      {loading ? (
        <div className="loading">Загрузка...</div>
      ) : alerts.length === 0 ? (
        <div className="empty-state">
          <p style={{ fontSize: '3rem', marginBottom: '12px' }}>🔔</p>
          <p style={{ color: 'var(--text-secondary)' }}>Уведомлений нет</p>
        </div>
      ) : (
        <div className="alerts-list">
          {alerts.map((alert) => {
            const config = STATUS_CONFIG[alert.status] || STATUS_CONFIG.info
            return (
              <div key={alert.id} className={`alert-item status-${alert.status}`}>
                <div className="alert-icon">{config.icon}</div>
                <div className="alert-content">
                  <div className="alert-message">{alert.message}</div>
                  <div className="alert-meta">
                    <span className="alert-status" style={{ color: config.color, background: config.bg }}>
                      {alert.status.toUpperCase()}
                    </span>
                    <span className="alert-time">
                      {new Date(alert.created_at).toLocaleString('ru-RU')}
                    </span>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default AlertsPanel
