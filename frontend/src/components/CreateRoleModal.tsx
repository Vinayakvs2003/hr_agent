import { useState } from 'react'
import api from '../api'

export default function CreateRoleModal({ onClose, onCreated }: { onClose: () => void; onCreated: () => void }) {
  const [form, setForm] = useState({
    title: '',
    description: '',
    experience_level: 'mid',
    headcount_target: 1,
    required_skills: '',
  })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await api.post('/roles/', {
        ...form,
        headcount_target: Number(form.headcount_target),
        required_skills: form.required_skills.split(',').map(s => s.trim()).filter(Boolean),
      })
      onCreated()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to create role')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white rounded-2xl shadow-2xl p-6 w-full max-w-lg">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold">Create New Role</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Job Title</label>
            <input className="w-full border rounded-lg px-3 py-2" value={form.title}
              onChange={e => setForm({ ...form, title: e.target.value })} required />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Job Description</label>
            <textarea className="w-full border rounded-lg px-3 py-2 h-28 resize-none" value={form.description}
              onChange={e => setForm({ ...form, description: e.target.value })} required />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium mb-1">Experience Level</label>
              <select className="w-full border rounded-lg px-3 py-2" value={form.experience_level}
                onChange={e => setForm({ ...form, experience_level: e.target.value })}>
                <option value="junior">Junior</option>
                <option value="mid">Mid</option>
                <option value="senior">Senior</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Headcount Target</label>
              <input type="number" min={1} className="w-full border rounded-lg px-3 py-2"
                value={form.headcount_target}
                onChange={e => setForm({ ...form, headcount_target: Number(e.target.value) })} />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Required Skills (comma-separated)</label>
            <input className="w-full border rounded-lg px-3 py-2" value={form.required_skills}
              onChange={e => setForm({ ...form, required_skills: e.target.value })}
              placeholder="Python, FastAPI, PostgreSQL" />
          </div>
          <div className="flex gap-3 justify-end">
            <button type="button" onClick={onClose}
              className="px-4 py-2 border rounded-lg text-sm hover:bg-gray-50">Cancel</button>
            <button type="submit" disabled={loading}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-semibold hover:bg-blue-700 disabled:opacity-50">
              {loading ? 'Creating...' : 'Create Role'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
