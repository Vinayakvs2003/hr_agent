import { Routes, Route, Link } from 'react-router-dom'
import ApplyPage from './pages/ApplyPage'
import InterviewPage from './pages/InterviewPage'
import ScreeningPage from './pages/ScreeningPage'
import AvailabilityPage from './pages/AvailabilityPage'
import MeetingPage from './pages/MeetingPage'
import DashboardPage from './pages/DashboardPage'

export default function App() {
  return (
    <div className="min-h-screen">
      <nav className="bg-blue-700 text-white px-6 py-3 flex gap-6 items-center shadow">
        <span className="font-bold text-lg">HR Agent</span>
        <Link to="/" className="hover:underline">Apply</Link>
        <Link to="/dashboard" className="hover:underline">HR Dashboard</Link>
      </nav>
      <main className="p-6 max-w-5xl mx-auto">
        <Routes>
          <Route path="/" element={<ApplyPage />} />
          <Route path="/interview/:candidateId" element={<InterviewPage />} />
          <Route path="/screening/:candidateId" element={<ScreeningPage />} />
          <Route path="/availability/:candidateId" element={<AvailabilityPage />} />
          <Route path="/meeting/:candidateId" element={<MeetingPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
        </Routes>
      </main>
    </div>
  )
}
