import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add JWT token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      window.location.reload()
    }
    return Promise.reject(error)
  }
)

// Auth
export const login = (username, password) => {
  const formData = new FormData()
  formData.append('username', username)
  formData.append('password', password)
  return api.post('/auth/login', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
}

export const changePassword = (oldPassword, newPassword) =>
  api.post('/auth/change-password', { old_password: oldPassword, new_password: newPassword })

export const getMe = () => api.get('/auth/me')

// Monitors
export const getMonitors = () => api.get('/monitors/')
export const getMonitor = (id) => api.get(`/monitors/${id}`)
export const createMonitor = (data) => api.post('/monitors/', data)
export const updateMonitor = (id, data) => api.put(`/monitors/${id}`, data)
export const deleteMonitor = (id) => api.delete(`/monitors/${id}`)
export const triggerCheck = (id) => api.post(`/monitors/${id}/check`)
export const getMonitorStats = () => api.get('/monitors/stats')

// Checks
export const getChecks = (params) => api.get('/checks/', { params })
export const getLatestCheck = (monitorId) => api.get(`/checks/monitor/${monitorId}/latest`)

// Alerts
export const getAlerts = (params) => api.get('/alerts/', { params })

export default api
