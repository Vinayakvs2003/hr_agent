import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getScreeningQuestions, submitScreening } from '../api'

export default function ScreeningPage() {
  const { candidateId } = useParams<{ candidateId: string }>()
  const navigate = useNavigate()
  const [questions, setQuestions] = useState<string[]>([])
  const [answers, setAnswers] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    if (!candidateId) return
    getScreeningQuestions(candidateId)
      .then(data => {
        setQuestions(data.questions)
        setAnswers(new Array(data.questions.length).fill(''))
      })
      .finally(() => setLoading(false))
  }, [candidateId])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!candidateId) return
    setSubmitting(true)
    const responses = questions.map((q, i) => ({ question: q, answer: answers[i] }))
    await submitScreening(candidateId, responses)
    navigate(`/meeting/${candidateId}`)
  }

  if (loading) return <div className="text-center mt-20 text-gray-500">Loading screening questions...</div>

  return (
    <div className="max-w-2xl mx-auto mt-10 p-6 bg-white rounded-xl shadow">
      <h1 className="text-2xl font-bold mb-2">HR Screening</h1>
      <p className="text-gray-500 mb-6 text-sm">Please answer the following questions honestly.</p>
      <form onSubmit={handleSubmit} className="space-y-5">
        {questions.map((q, i) => (
          <div key={i}>
            <label className="block font-medium mb-1">{i + 1}. {q}</label>
            <textarea
              className="w-full border rounded-lg px-3 py-2 h-20 resize-none"
              value={answers[i]}
              onChange={e => {
                const updated = [...answers]
                updated[i] = e.target.value
                setAnswers(updated)
              }}
              required
            />
          </div>
        ))}
        <button type="submit" disabled={submitting}
          className="w-full bg-blue-600 text-white py-2 rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50">
          {submitting ? 'Submitting...' : 'Submit Responses'}
        </button>
      </form>
    </div>
  )
}
