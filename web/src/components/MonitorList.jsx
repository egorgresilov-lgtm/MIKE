import React, { useState } from 'react'
import MonitorCard from './MonitorCard'
import MonitorForm from './MonitorForm'
import './MonitorList.css'
import { deleteMonitor, createMonitor, updateMonitor } from '../api/client'

function MonitorList({ monitors, onRefresh }) {
  const [showForm, setShowForm] = useState(false)
  const [editingMonitor, setEditingMonitor] = useState(null)
  const [deletingId, setDeletingId] = useState(null)

  const handleAdd = () => {
    setEditingMonitor(null)
    setShowForm(true)
  }

  const handleEdit = (monitor) => {
    setEditingMonitor(monitor)
    setShowForm(true)
  }

  const handleCloseForm = () => {
    setShowForm(false)
    setEditingMonitor(null)
  }

  const handleSave = async (data) => {
    try {
      if (editingMonitor) {
        await updateMonitor(editingMonitor.id, data)
      } else {
        await createMonitor(data)
      }
      handleCloseForm()
      onRefresh()
    } catch (err) {
      alert('Ошибка при сохранении')
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Удалить этот монитор?')) return
    try {
      await deleteMonitor(id)
      onRefresh()
    } catch (err) {
      alert('Ошибка при удалении')
    }
  }

  const handleTriggerCheck = async (id) => {
    try {
      await fetch(`/api/monitors/${id}/check`, { method: 'POST' })
      setTimeout(onRefresh, 2000)
    } catch (err) {
      alert('Ошибка при запуске проверки')
    }
  }

  return (
    <div>
      <div className="monitors-header">
        <h2>Мониторы</h2>
        <button className="add-btn" onClick={handleAdd}>
          + Добавить монитор
        </button>
      </div>

      {monitors.length === 0 ? (
        <div className="empty-state">
          <p style={{ fontSize: '3rem', marginBottom: '12px' }}>🔍</p>
          <p style={{ color: 'var(--text-secondary)' }}>Нет активных мониторов</p>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
            Добавьте первый монитор для начала мониторинга
          </p>
        </div>
      ) : (
        <div className="monitors-grid">
          {monitors.map((monitor) => (
            <MonitorCard
              key={monitor.id}
              monitor={monitor}
              onEdit={handleEdit}
              onDelete={() => handleDelete(monitor.id)}
              onTriggerCheck={() => handleTriggerCheck(monitor.id)}
            />
          ))}
        </div>
      )}

      {showForm && (
        <div className="modal-overlay" onClick={handleCloseForm}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <MonitorForm
              monitor={editingMonitor}
              onSave={handleSave}
              onClose={handleCloseForm}
            />
          </div>
        </div>
      )}
    </div>
  )
}

export default MonitorList
