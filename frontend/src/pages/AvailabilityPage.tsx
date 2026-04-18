import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { submitAvailability } from '../api'

export default function AvailabilityPage() {
  const { candidateId } = useParams<{ candidateId: string }>()
  const navigate = useNavigate()
  const [slots, setSlots] = useState(['', '', ''])
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<any>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!candidateId) return
    const validSlots = slots.filter(s => s.trim())
    if (!validSlots.length) return
    setSubmitting(true)
    try {
      const res = await submitAvailability(candidateId, validSlots)
      setResult(res.data)
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to submit availability')
    } finally {
      setSubmitting(false)
    }
  }

  if (result) {
    return (
      <div className="max-w-lg mx-auto mt-10 p-6 bg-white rounded-xl shadow text-center">
        <h2 className="text-2xl font-bold mb-2 text-green-600">Interview Scheduled!</h2>
        <p className="text-gray-600 mb-2">Scheduled: <strong>{result.scheduled_slot}</strong></p>
        <p className="text-gray-600 mb-4">
          Meeting Link: <a href={result.meeting_link} className="text-blue-600 underline" target="_blank">{result.meeting_link}</a>
        </p>
        <p className="text-sm text-gray-400">Confirmation emails have been sent to you and the HR team.</p>
      </div>
    )
  }

  return (
    <div className="max-w-lg mx-auto mt-10 p-6 bg-white rounded-xl shadow">
      <h1 className="text-2xl font-bold mb-2">Select Your Availability</h1>
      <p className="text-gray-500 mb-6 text-sm">Provide up to 3 preferred interview slots.</p>
      <form onSubmit={handleSubmit} className="space-y-4">
        {slots.map((slot, i) => (
          <div key={i}>
            <label className="block text-sm font-medium mb-1">Slot {i + 1}</label>
            <input
              type="datetime-local"
              className="w-full border rounded-lg px-3 py-2"
              value={slot}
              onChange={e => {
                const updated = [...slots]
                updated[i] = e.target.value
                setSlots(updated)
              }}
            />
          </div>
        ))}
        <button type="submit" disabled={submitting}
          className="w-full bg-blue-600 text-white py-2 rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50">
          {submitting ? 'Scheduling...' : 'Confirm Availability'}
        </button>
      </form>
    </div>
  )
}
