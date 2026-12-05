import React, { useState, useEffect } from 'react'
import { getChecks } from '../api/client'
import './CheckHistory.css'

function CheckHistory() {
  const [checks, setChecks] = useState([])
  const [loading, setLoading] = useState(true)
  const [monitorId, setMonitorId] = useState('')
  const [limit, setLimit] = useState(50)

  const fetchChecks = async () => {
    try {
      setLoading(true)
      const params = { limit }
      if (monitorId) params.monitor_id = monitorId
      const res = await getChecks(params)
      setChecks(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchChecks()
  }, [monitorId, limit])

  return (
    <div>
      <h2 style={{ marginBottom: '20px', fontSize: '1.5rem' }}>История проверок</h2>

      <div className="filters-bar">
        <div className="filter-group">
          <label>Monitor ID</label>
          <input
            type="number"
            value={monitorId}
            onChange={(e) => setMonitorId(e.target.value)}
            placeholder="Все мониторы"
          />
        </div>
        <div className="filter-group">
          <label>Лимит</label>
          <select value={limit} onChange={(e) => setLimit(Number(e.target.value))}>
            <option value={20}>20</option>
            <option value={50}>50</option>
            <option value={100}>100</option>
            <option value={500}>500</option>
          </select>
        </div>
        <button className="refresh-btn" onClick={fetchChecks}>🔄 Обновить</button>
      </div>

      {loading ? (
        <div className="loading">Загрузка...</div>
      ) : checks.length === 0 ? (
        <div className="empty-state">
          <p style={{ fontSize: '3rem', marginBottom: '12px' }}>📋</p>
          <p style={{ color: 'var(--text-secondary)' }}>Проверок пока нет</p>
        </div>
      ) : (
        <div className="checks-table-wrapper">
          <table className="checks-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Monitor</th>
                <th>Статус</th>
                <th>Время</th>
                <th>Результат</th>
                <th>Время проверки</th>
              </tr>
            </thead>
            <tbody>
              {checks.map((check) => (
                <tr key={check.id}>
                  <td>{check.id}</td>
                  <td>{check.monitor_id}</td>
                  <td>
                    <span className={`status-badge ${check.is_up === null ? 'pending' : check.is_up ? 'up' : 'down'}`}>
                      {check.is_up === null ? '—' : check.is_up ? 'Online' : 'Offline'}
                    </span>
                  </td>
                  <td>{check.status_code || '—'}</td>
                  <td>{check.response_time_ms ? `${check.response_time_ms.toFixed(0)}мс` : '—'}</td>
                  <td>{new Date(check.checked_at).toLocaleString('ru-RU')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default CheckHistory
