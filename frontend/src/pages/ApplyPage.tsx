import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import api, { getRoles } from '../api'

export default function ApplyPage() {
  const [roles, setRoles] = useState<any[]>([])
  const [form, setForm] = useState({ name: '', email: '', phone: '', role_id: '' })
  const [resume, setResume] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const navigate = useNavigate()

  useEffect(() => {
    getRoles().then(setRoles)
  }, [])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!resume || !form.role_id) return
    setLoading(true)
    const fd = new FormData()
    Object.entries(form).forEach(([k, v]) => fd.append(k, v))
    fd.append('resume', resume)
    try {
      const res = await api.post('/candidates/apply', fd)
      setResult(res.data)
      if (res.data.passed) {
        setTimeout(() => navigate(`/interview/${res.data.candidate_id}`), 2000)
      }
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Submission failed')
    } finally {
      setLoading(false)
    }
  }

  if (result) {
    return (
      <div className="max-w-lg mx-auto mt-10 p-6 bg-white rounded-xl shadow text-center">
        <h2 className="text-2xl font-bold mb-2">Application Submitted</h2>
        <p className="text-gray-600 mb-4">ATS Score: <strong>{result.ats_score?.toFixed(1)}%</strong></p>
        {result.passed ? (
          <p className="text-green-600 font-semibold">Congratulations! Proceeding to technical interview...</p>
        ) : (
          <p className="text-red-500 font-semibold">Unfortunately, your profile did not meet the minimum requirements. A rejection email has been sent.</p>
        )}
      </div>
    )
  }

  return (
    <div className="max-w-lg mx-auto mt-10 p-6 bg-white rounded-xl shadow">
      <h1 className="text-2xl font-bold mb-6">Apply for a Position</h1>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">Role</label>
          <select
            className="w-full border rounded-lg px-3 py-2"
            value={form.role_id}
            onChange={e => setForm({ ...form, role_id: e.target.value })}
            required
          >
            <option value="">Select a role...</option>
            {roles.map(r => (
              <option key={r.id} value={r.id}>{r.title} ({r.experience_level})</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Full Name</label>
          <input className="w-full border rounded-lg px-3 py-2" value={form.name}
            onChange={e => setForm({ ...form, name: e.target.value })} required />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Email</label>
          <input type="email" className="w-full border rounded-lg px-3 py-2" value={form.email}
            onChange={e => setForm({ ...form, email: e.target.value })} required />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Phone (optional)</label>
          <input className="w-full border rounded-lg px-3 py-2" value={form.phone}
            onChange={e => setForm({ ...form, phone: e.target.value })} />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Resume (PDF/DOCX)</label>
          <input type="file" accept=".pdf,.docx,.doc" className="w-full border rounded-lg px-3 py-2"
            onChange={e => setResume(e.target.files?.[0] || null)} required />
        </div>
        <button type="submit" disabled={loading}
          className="w-full bg-blue-600 text-white py-2 rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50">
          {loading ? 'Submitting...' : 'Submit Application'}
        </button>
      </form>
    </div>
  )
}
