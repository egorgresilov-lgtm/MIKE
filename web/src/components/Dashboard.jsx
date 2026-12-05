import React from 'react'
import './Dashboard.css'

function Dashboard({ stats, monitors }) {
  if (!stats) return <div className="loading">Загрузка статистики...</div>

  return (
    <div>
      <h2 style={{ marginBottom: '20px', fontSize: '1.5rem' }}>Обзор системы</h2>
      
      <div className="stats-grid">
        <div className="stat-card total">
          <div className="stat-label">Всего мониторов</div>
          <div className="stat-value">{stats.total_monitors}</div>
        </div>
        <div className="stat-card up">
          <div className="stat-label">Работают</div>
          <div className="stat-value">{stats.monitors_up}</div>
        </div>
        <div className="stat-card down">
          <div className="stat-label">Недоступны</div>
          <div className="stat-value">{stats.monitors_down}</div>
        </div>
        <div className="stat-card disabled">
          <div className="stat-label">Отключены</div>
          <div className="stat-value">{stats.monitors_disabled}</div>
        </div>
        {stats.avg_response_time_ms && (
          <div className="stat-card avg-time">
            <div className="stat-label">Среднее время ответа</div>
            <div className="stat-value">{stats.avg_response_time_ms.toFixed(0)}мс</div>
          </div>
        )}
      </div>

      <div className="dashboard-sections">
        <div className="section-card">
          <h3 style={{ marginBottom: '16px', fontSize: '1.1rem' }}>Статус мониторов</h3>
          {monitors.length === 0 ? (
            <p style={{ color: 'var(--text-secondary)' }}>Нет активных мониторов</p>
          ) : (
            <div className="monitors-status-list">
              {monitors.map((m) => (
                <div key={m.id} className={`monitor-status-item ${m.is_enabled ? '' : 'disabled'}`}>
                  <div className="monitor-status-info">
                    <span className="monitor-name">{m.name}</span>
                    <span className="monitor-url">{m.url}</span>
                  </div>
                  <div className="monitor-status-badge">
                    {m.is_enabled ? (
                      m.is_up === null ? (
                        <span className="badge pending">Ожидание</span>
                      ) : m.is_up ? (
                        <span className="badge success">Online</span>
                      ) : (
                        <span className="badge danger">Offline</span>
                      )
                    ) : (
                      <span className="badge muted">Отключен</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="section-card">
          <h3 style={{ marginBottom: '16px', fontSize: '1.1rem' }}>Последние проверки</h3>
          {monitors.filter(m => m.last_checked_at).length === 0 ? (
            <p style={{ color: 'var(--text-secondary)' }}>Проверок пока нет</p>
          ) : (
            <div className="recent-checks">
              {monitors
                .filter(m => m.last_checked_at)
                .sort((a, b) => new Date(b.last_checked_at) - new Date(a.last_checked_at))
                .slice(0, 5)
                .map((m) => (
                  <div key={m.id} className="recent-check-item">
                    <div className="check-time">
                      {new Date(m.last_checked_at).toLocaleTimeString('ru-RU')}
                    </div>
                    <div className="check-status">
                      <span className={`status-dot ${m.is_up ? 'up' : 'down'}`} />
                      <span>{m.name}</span>
                    </div>
                    <div className="check-response">
                      {m.last_response_time_ms?.toFixed(0)}мс
                    </div>
                  </div>
                ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
