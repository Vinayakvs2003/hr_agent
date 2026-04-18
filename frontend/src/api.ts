import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export default api

export const getRoles = () => api.get('/roles/').then(r => r.data)
export const getRole = (id: string) => api.get(`/roles/${id}`).then(r => r.data)
export const getRoleSummary = (id: string) => api.get(`/roles/${id}/summary`).then(r => r.data)

export const getCandidate = (id: string) => api.get(`/candidates/${id}`).then(r => r.data)
export const getDashboardOverview = () => api.get('/dashboard/overview').then(r => r.data)
export const getDashboardCandidates = (params?: { role_id?: string; stage?: string }) =>
  api.get('/dashboard/candidates', { params }).then(r => r.data)
export const getInterviewQA = (candidateId: string) =>
  api.get(`/dashboard/candidates/${candidateId}/interview-qa`).then(r => r.data)
export const updateStage = (candidateId: string, stage: string) =>
  api.patch('/dashboard/candidates/stage', { candidate_id: candidateId, stage })

export const getScreeningQuestions = (candidateId: string) =>
  api.get(`/screening/${candidateId}/questions`).then(r => r.data)
export const submitScreening = (candidateId: string, responses: any[]) =>
  api.post('/screening/submit', { candidate_id: candidateId, responses })

export const submitAvailability = (candidateId: string, slots: string[]) =>
  api.post('/candidates/availability', { candidate_id: candidateId, slots })
