import React from 'react'
import './MonitorCard.css'

function MonitorCard({ monitor, onEdit, onDelete, onTriggerCheck }) {
  const getStatusBadge = () => {
    if (!monitor.is_enabled) {
      return <span className="status-badge disabled">Отключен</span>
    }
    if (monitor.is_up === null) {
      return <span className="status-badge pending">Ожидание</span>
    }
    return monitor.is_up ? (
      <span className="status-badge up">Online</span>
    ) : (
      <span className="status-badge down">Offline</span>
    )
  }

  const formatTime = (dateStr) => {
    if (!dateStr) return '—'
    return new Date(dateStr).toLocaleString('ru-RU')
  }

  return (
    <div className={`monitor-card ${!monitor.is_enabled ? 'disabled' : ''}`}>
      <div className="card-header">
        <div className="card-title">
          {monitor.method}
        </div>
        {getStatusBadge()}
      </div>
      
      <div className="card-url">{monitor.url}</div>
      
      <div className="card-stats">
        <div className="stat-item">
          <span className="stat-item-label">Статус</span>
          <span className="stat-item-value">{monitor.last_status_code || '—'}</span>
        </div>
        <div className="stat-item">
          <span className="stat-item-label">Время</span>
          <span className="stat-item-value">
            {monitor.last_response_time_ms ? `${monitor.last_response_time_ms.toFixed(0)}мс` : '—'}
          </span>
        </div>
        <div className="stat-item">
          <span className="stat-item-label">Интервал</span>
          <span className="stat-item-value">{monitor.check_interval_seconds}с</span>
        </div>
        <div className="stat-item">
          <span className="stat-item-label">Последняя проверка</span>
          <span className="stat-item-value" style={{ fontSize: '0.85rem' }}>
            {formatTime(monitor.last_checked_at)}
          </span>
        </div>
      </div>
      
      <div className="card-actions">
        <button className="card-action-btn" onClick={onTriggerCheck}>
          🔄 Проверить
        </button>
        <button className="card-action-btn" onClick={() => onEdit(monitor)}>
          ✏️ Изменить
        </button>
        <button className="card-action-btn danger" onClick={onDelete}>
          🗑 Удалить
        </button>
      </div>
    </div>
  )
}

export default MonitorCard
