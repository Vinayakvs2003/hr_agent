import { useState } from 'react'
import { updateStage, getInterviewQA } from '../api'

const STAGE_COLORS: Record<string, string> = {
  applied: 'bg-gray-100 text-gray-700',
  ats_passed: 'bg-blue-100 text-blue-700',
  ats_rejected: 'bg-red-100 text-red-700',
  technical_interview: 'bg-purple-100 text-purple-700',
  hr_screening: 'bg-orange-100 text-orange-700',
  interview_scheduled: 'bg-teal-100 text-teal-700',
  hired: 'bg-green-100 text-green-700',
  rejected: 'bg-red-100 text-red-700',
}

const STAGES = ['applied', 'ats_passed', 'ats_rejected', 'technical_interview', 'hr_screening', 'interview_scheduled', 'hired', 'rejected']

export default function CandidateTable({ candidates, onRefresh }: { candidates: any[]; onRefresh: () => void }) {
  const [expandedId, setExpandedId] = useState<string | null>(null)
  const [qaData, setQaData] = useState<Record<string, any[]>>({})

  const handleStageChange = async (candidateId: string, stage: string) => {
    await updateStage(candidateId, stage)
    onRefresh()
  }

  const toggleExpand = async (candidateId: string) => {
    if (expandedId === candidateId) {
      setExpandedId(null)
      return
    }
    setExpandedId(candidateId)
    if (!qaData[candidateId]) {
      const qa = await getInterviewQA(candidateId)
      setQaData(prev => ({ ...prev, [candidateId]: qa }))
    }
  }

  if (!candidates.length) {
    return <div className="bg-white rounded-xl shadow p-6 text-center text-gray-400">No candidates found.</div>
  }

  return (
    <div className="bg-white rounded-xl shadow overflow-hidden">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 border-b">
          <tr>
            <th className="text-left px-4 py-3 font-semibold text-gray-600">Name</th>
            <th className="text-left px-4 py-3 font-semibold text-gray-600">Email</th>
            <th className="text-left px-4 py-3 font-semibold text-gray-600">Stage</th>
            <th className="text-left px-4 py-3 font-semibold text-gray-600">ATS</th>
            <th className="text-left px-4 py-3 font-semibold text-gray-600">Tech</th>
            <th className="text-left px-4 py-3 font-semibold text-gray-600">Actions</th>
          </tr>
        </thead>
        <tbody>
          {candidates.map((c: any) => (
            <>
              <tr key={c.id} className="border-b hover:bg-gray-50">
                <td className="px-4 py-3 font-medium">{c.name}</td>
                <td className="px-4 py-3 text-gray-500">{c.email}</td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${STAGE_COLORS[c.pipeline_stage] || ''}`}>
                    {c.pipeline_stage?.replace(/_/g, ' ')}
                  </span>
                </td>
                <td className="px-4 py-3">{c.ats_score != null ? `${c.ats_score.toFixed(0)}%` : '—'}</td>
                <td className="px-4 py-3">{c.technical_score != null ? `${c.technical_score.toFixed(0)}%` : '—'}</td>
                <td className="px-4 py-3 flex gap-2">
                  <select
                    className="border rounded px-2 py-1 text-xs"
                    value={c.pipeline_stage}
                    onChange={e => handleStageChange(c.id, e.target.value)}
                  >
                    {STAGES.map(s => <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>)}
                  </select>
                  <button onClick={() => toggleExpand(c.id)}
                    className="text-blue-600 text-xs underline">
                    {expandedId === c.id ? 'Hide' : 'Q&A'}
                  </button>
                </td>
              </tr>
              {expandedId === c.id && qaData[c.id] && (
                <tr key={`${c.id}-qa`}>
                  <td colSpan={6} className="px-4 py-3 bg-gray-50">
                    <div className="space-y-2">
                      {qaData[c.id].length === 0 && <p className="text-gray-400 text-xs">No interview Q&A recorded.</p>}
                      {qaData[c.id].map((qa: any, i: number) => (
                        <div key={i} className="text-xs border rounded p-2 bg-white">
                          <p className="font-semibold">Q{i + 1}: {qa.question}</p>
                          <p className="text-gray-600 mt-1">A: {qa.answer || '(no answer)'}</p>
                          <p className="text-blue-600 mt-1">Score: {qa.score}/10 — {qa.reasoning}</p>
                        </div>
                      ))}
                    </div>
                  </td>
                </tr>
              )}
            </>
          ))}
        </tbody>
      </table>
    </div>
  )
}
