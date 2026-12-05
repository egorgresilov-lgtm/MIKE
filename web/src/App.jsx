import React, { useState, useEffect } from 'react'
import { getMonitors, getMonitorStats, getAlerts } from './api/client'
import Header from './components/Header'
import Dashboard from './components/Dashboard'
import MonitorList from './components/MonitorList'
import CheckHistory from './components/CheckHistory'
import AlertsPanel from './components/AlertsPanel'
import Login from './components/Login'

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [username, setUsername] = useState(null)
  const [activeTab, setActiveTab] = useState('monitors')
  const [monitors, setMonitors] = useState([])
  const [stats, setStats] = useState(null)
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const token = localStorage.getItem('token')
    const user = localStorage.getItem('username')
    if (token && user) {
      setIsAuthenticated(true)
      setUsername(user)
    }
  }, [])

  const handleLogin = (user) => {
    setIsAuthenticated(true)
    setUsername(user)
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    setIsAuthenticated(false)
    setUsername(null)
    setMonitors([])
    setStats(null)
    setAlerts([])
  }

  const fetchData = async () => {
    try {
      setLoading(true)
      setError(null)
      const [monitorsRes, statsRes, alertsRes] = await Promise.all([
        getMonitors(),
        getMonitorStats(),
        getAlerts({ limit: 20 }),
      ])
      setMonitors(monitorsRes.data)
      setStats(statsRes.data)
      setAlerts(alertsRes.data)
    } catch (err) {
      if (err.response?.status === 401) {
        handleLogout()
        return
      }
      setError('Не удалось загрузить данные.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isAuthenticated) {
      fetchData()
      const interval = setInterval(fetchData, 30000)
      return () => clearInterval(interval)
    }
  }, [isAuthenticated])

  const refreshData = () => {
    fetchData()
  }

  if (!isAuthenticated) {
    return <Login onLogin={handleLogin} />
  }

  return (
    <div className="app">
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onRefresh={refreshData}
        loading={loading}
        stats={stats}
        username={username}
        onLogout={handleLogout}
      />
      <main className="main-content">
        {error && <div className="error-banner">{error}</div>}
        {loading && !stats ? (
          <div className="loading">Загрузка...</div>
        ) : (
          <>
            {activeTab === 'dashboard' && <Dashboard stats={stats} monitors={monitors} />}
            {activeTab === 'monitors' && <MonitorList monitors={monitors} onRefresh={refreshData} />}
            {activeTab === 'checks' && <CheckHistory />}
            {activeTab === 'alerts' && <AlertsPanel alerts={alerts} />}
          </>
        )}
      </main>
    </div>
  )
}

export default App
