import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'

const COLORS: Record<string, string> = {
  applied: '#94a3b8',
  ats_passed: '#60a5fa',
  ats_rejected: '#f87171',
  technical_interview: '#a78bfa',
  hr_screening: '#fb923c',
  interview_scheduled: '#34d399',
  hired: '#22c55e',
  rejected: '#ef4444',
}

export default function PipelineChart({ data }: { data: Record<string, number> }) {
  const chartData = Object.entries(data).map(([stage, count]) => ({
    stage: stage.replace(/_/g, ' '),
    count,
    key: stage,
  }))

  return (
    <div className="bg-white rounded-xl shadow p-4">
      <h2 className="font-semibold mb-3 text-gray-700">Pipeline Overview</h2>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={chartData}>
          <XAxis dataKey="stage" tick={{ fontSize: 11 }} />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Bar dataKey="count">
            {chartData.map((entry) => (
              <Cell key={entry.key} fill={COLORS[entry.key] || '#94a3b8'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
