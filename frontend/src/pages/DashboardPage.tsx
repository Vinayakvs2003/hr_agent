import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getDashboardOverview, getDashboardCandidates, getRoles } from '../api'
import CandidateTable from '../components/CandidateTable'
import PipelineChart from '../components/PipelineChart'
import ChatBot from '../components/ChatBot'
import CreateRoleModal from '../components/CreateRoleModal'

export default function DashboardPage() {
  const [roleFilter, setRoleFilter] = useState('')
  const [stageFilter, setStageFilter] = useState('')
  const [showCreateRole, setShowCreateRole] = useState(false)

  const { data: overview, refetch: refetchOverview } = useQuery({
    queryKey: ['overview'],
    queryFn: getDashboardOverview,
  })

  const { data: candidates = [], refetch: refetchCandidates } = useQuery({
    queryKey: ['candidates', roleFilter, stageFilter],
    queryFn: () => getDashboardCandidates({
      role_id: roleFilter || undefined,
      stage: stageFilter || undefined,
    }),
  })

  const { data: roles = [] } = useQuery({ queryKey: ['roles'], queryFn: getRoles })

  const stages = [
    'applied', 'ats_passed', 'ats_rejected', 'technical_interview',
    'hr_screening', 'interview_scheduled', 'hired', 'rejected',
  ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">HR Dashboard</h1>
        <button
          onClick={() => setShowCreateRole(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-blue-700"
        >
          + New Role
        </button>
      </div>

      {/* Overview cards */}
      {overview && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard label="Total Candidates" value={overview.total_candidates} />
          <StatCard label="Active Roles" value={overview.total_roles} />
          <StatCard label="ATS Passed" value={overview.stage_counts?.ats_passed || 0} />
          <StatCard label="Hired" value={overview.stage_counts?.hired || 0} />
        </div>
      )}

      {/* Pipeline chart */}
      {overview?.stage_counts && <PipelineChart data={overview.stage_counts} />}

      {/* Filters */}
      <div className="flex gap-3 flex-wrap">
        <select className="border rounded-lg px-3 py-2 text-sm" value={roleFilter}
          onChange={e => setRoleFilter(e.target.value)}>
          <option value="">All Roles</option>
          {roles.map((r: any) => <option key={r.id} value={r.id}>{r.title}</option>)}
        </select>
        <select className="border rounded-lg px-3 py-2 text-sm" value={stageFilter}
          onChange={e => setStageFilter(e.target.value)}>
          <option value="">All Stages</option>
          {stages.map(s => <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>)}
        </select>
        <button onClick={() => { refetchCandidates(); refetchOverview() }}
          className="border rounded-lg px-3 py-2 text-sm hover:bg-gray-100">
          Refresh
        </button>
      </div>

      {/* Candidate table */}
      <CandidateTable candidates={candidates} onRefresh={refetchCandidates} />

      {/* HR Chatbot */}
      <ChatBot />

      {showCreateRole && (
        <CreateRoleModal onClose={() => setShowCreateRole(false)} onCreated={() => { setShowCreateRole(false); refetchOverview() }} />
      )}
    </div>
  )
}

function StatCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="bg-white rounded-xl shadow p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className="text-3xl font-bold text-blue-700">{value}</p>
    </div>
  )
}
