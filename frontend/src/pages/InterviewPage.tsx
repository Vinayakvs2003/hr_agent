import { useEffect, useRef, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'

const TIMER_SECONDS = 30

export default function InterviewPage() {
  const { candidateId } = useParams<{ candidateId: string }>()
  const navigate = useNavigate()
  const wsRef = useRef<WebSocket | null>(null)

  const [status, setStatus] = useState<'connecting' | 'question' | 'evaluated' | 'complete' | 'error'>('connecting')
  const [question, setQuestion] = useState('')
  const [questionIndex, setQuestionIndex] = useState(0)
  const [totalQuestions, setTotalQuestions] = useState(5)
  const [answer, setAnswer] = useState('')
  const [timeLeft, setTimeLeft] = useState(TIMER_SECONDS)
  const [lastEval, setLastEval] = useState<{ score: number; reasoning: string } | null>(null)
  const [totalScore, setTotalScore] = useState<number | null>(null)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const startTimeRef = useRef<number>(Date.now())

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/interview/${candidateId}`)
    wsRef.current = ws

    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data)
      if (msg.type === 'question') {
        setQuestion(msg.question)
        setQuestionIndex(msg.index)
        setTotalQuestions(msg.total)
        setAnswer('')
        setTimeLeft(TIMER_SECONDS)
        setLastEval(null)
        setStatus('question')
        startTimeRef.current = Date.now()
        startTimer()
      } else if (msg.type === 'evaluated') {
        setLastEval({ score: msg.score, reasoning: msg.reasoning })
        setStatus('evaluated')
        stopTimer()
      } else if (msg.type === 'complete') {
        setTotalScore(msg.total_score)
        setStatus('complete')
        stopTimer()
        setTimeout(() => navigate(`/screening/${candidateId}`), 3000)
      } else if (msg.type === 'error') {
        setStatus('error')
      }
    }

    ws.onerror = () => setStatus('error')

    return () => {
      ws.close()
      stopTimer()
    }
  }, [candidateId])

  const startTimer = () => {
    stopTimer()
    timerRef.current = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          stopTimer()
          submitAnswer(true)
          return 0
        }
        return prev - 1
      })
    }, 1000)
  }

  const stopTimer = () => {
    if (timerRef.current) clearInterval(timerRef.current)
  }

  const submitAnswer = (timedOut = false) => {
    stopTimer()
    const timeTaken = Math.round((Date.now() - startTimeRef.current) / 1000)
    wsRef.current?.send(JSON.stringify({
      type: 'answer',
      index: questionIndex,
      answer: timedOut ? '' : answer,
      time_taken: timeTaken,
    }))
    setStatus('evaluated')
  }

  if (status === 'connecting') {
    return <div className="text-center mt-20 text-gray-500">Connecting to interview session...</div>
  }

  if (status === 'error') {
    return <div className="text-center mt-20 text-red-500">Connection error. Please try again.</div>
  }

  if (status === 'complete') {
    return (
      <div className="max-w-lg mx-auto mt-10 p-6 bg-white rounded-xl shadow text-center">
        <h2 className="text-2xl font-bold mb-2">Interview Complete!</h2>
        <p className="text-gray-600">Your technical score: <strong>{totalScore?.toFixed(1)}%</strong></p>
        <p className="text-sm text-gray-400 mt-2">Proceeding to HR screening...</p>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto mt-10 p-6 bg-white rounded-xl shadow">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-xl font-bold">Technical Interview</h1>
        <span className="text-sm text-gray-500">Question {questionIndex + 1} / {totalQuestions}</span>
      </div>

      {/* Timer */}
      <div className={`text-center text-4xl font-mono font-bold mb-4 ${timeLeft <= 10 ? 'text-red-500' : 'text-blue-600'}`}>
        {timeLeft}s
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2 mb-6">
        <div
          className={`h-2 rounded-full transition-all ${timeLeft <= 10 ? 'bg-red-500' : 'bg-blue-500'}`}
          style={{ width: `${(timeLeft / TIMER_SECONDS) * 100}%` }}
        />
      </div>

      <p className="text-lg font-medium mb-4">{question}</p>

      {status === 'question' && (
        <>
          <textarea
            className="w-full border rounded-lg px-3 py-2 h-32 resize-none"
            placeholder="Type your answer here..."
            value={answer}
            onChange={e => setAnswer(e.target.value)}
            onPaste={e => e.preventDefault()}  // disable paste
            onCopy={e => e.preventDefault()}
          />
          <button
            onClick={() => submitAnswer()}
            className="mt-3 w-full bg-blue-600 text-white py-2 rounded-lg font-semibold hover:bg-blue-700"
          >
            Submit Answer
          </button>
        </>
      )}

      {status === 'evaluated' && lastEval && (
        <div className="mt-4 p-4 bg-gray-50 rounded-lg border">
          <p className="font-semibold">Score: {lastEval.score}/10</p>
          <p className="text-sm text-gray-600 mt-1">{lastEval.reasoning}</p>
          <p className="text-xs text-gray-400 mt-2">Next question loading...</p>
        </div>
      )}
    </div>
  )
}
