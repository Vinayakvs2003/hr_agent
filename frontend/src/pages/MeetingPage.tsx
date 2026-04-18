import { useEffect, useRef, useState } from 'react'
import { useParams } from 'react-router-dom'

export default function MeetingPage() {
  const { candidateId } = useParams<{ candidateId: string }>()
  const localVideoRef = useRef<HTMLVideoElement>(null)
  const [stream, setStream] = useState<MediaStream | null>(null)
  const [error, setError] = useState('')
  const [muted, setMuted] = useState(false)
  const [videoOff, setVideoOff] = useState(false)
  const [joined, setJoined] = useState(false)

  const startCamera = async () => {
    try {
      const s = await navigator.mediaDevices.getUserMedia({ video: true, audio: true })
      setStream(s)
      if (localVideoRef.current) {
        localVideoRef.current.srcObject = s
      }
      setJoined(true)
    } catch (e: any) {
      setError('Could not access camera/microphone. Please allow permissions and try again.')
    }
  }

  const toggleMute = () => {
    if (!stream) return
    stream.getAudioTracks().forEach(t => { t.enabled = !t.enabled })
    setMuted(prev => !prev)
  }

  const toggleVideo = () => {
    if (!stream) return
    stream.getVideoTracks().forEach(t => { t.enabled = !t.enabled })
    setVideoOff(prev => !prev)
  }

  const endCall = () => {
    stream?.getTracks().forEach(t => t.stop())
    setStream(null)
    setJoined(false)
  }

  useEffect(() => {
    return () => {
      stream?.getTracks().forEach(t => t.stop())
    }
  }, [stream])

  if (!joined) {
    return (
      <div className="max-w-lg mx-auto mt-20 p-8 bg-white rounded-2xl shadow text-center">
        <div className="text-5xl mb-4">📹</div>
        <h1 className="text-2xl font-bold mb-2">Interview Meeting Room</h1>
        <p className="text-gray-500 mb-6 text-sm">
          Your HR screening is complete. Click below to join your video interview.
        </p>
        {error && <p className="text-red-500 text-sm mb-4">{error}</p>}
        <button
          onClick={startCamera}
          className="bg-blue-600 text-white px-8 py-3 rounded-xl font-semibold hover:bg-blue-700 text-lg"
        >
          Join Meeting
        </button>
        <p className="text-xs text-gray-400 mt-4">
          Candidate ID: {candidateId}
        </p>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto mt-6 p-4">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-xl font-bold text-gray-800">Interview in Progress</h1>
        <span className="text-sm text-green-600 font-medium flex items-center gap-1">
          <span className="w-2 h-2 bg-green-500 rounded-full inline-block animate-pulse" />
          Live
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        {/* Local video */}
        <div className="relative bg-gray-900 rounded-2xl overflow-hidden aspect-video">
          <video
            ref={localVideoRef}
            autoPlay
            muted
            playsInline
            className={`w-full h-full object-cover ${videoOff ? 'opacity-0' : ''}`}
          />
          {videoOff && (
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="w-20 h-20 rounded-full bg-gray-600 flex items-center justify-center text-3xl">👤</div>
            </div>
          )}
          <span className="absolute bottom-2 left-3 text-white text-xs bg-black/50 px-2 py-1 rounded">
            You (Candidate)
          </span>
        </div>

        {/* HR placeholder */}
        <div className="relative bg-gray-800 rounded-2xl overflow-hidden aspect-video flex items-center justify-center">
          <div className="text-center text-white">
            <div className="w-20 h-20 rounded-full bg-blue-600 flex items-center justify-center text-3xl mx-auto mb-2">👔</div>
            <p className="text-sm font-medium">HR Interviewer</p>
            <p className="text-xs text-gray-400 mt-1">Waiting to join...</p>
          </div>
          <span className="absolute bottom-2 left-3 text-white text-xs bg-black/50 px-2 py-1 rounded">
            HR Team
          </span>
        </div>
      </div>

      {/* Controls */}
      <div className="flex justify-center gap-4 mt-4">
        <button
          onClick={toggleMute}
          className={`w-14 h-14 rounded-full flex items-center justify-center text-xl shadow transition ${
            muted ? 'bg-red-500 text-white' : 'bg-white border-2 border-gray-200 text-gray-700 hover:bg-gray-100'
          }`}
          title={muted ? 'Unmute' : 'Mute'}
        >
          {muted ? '🔇' : '🎤'}
        </button>

        <button
          onClick={toggleVideo}
          className={`w-14 h-14 rounded-full flex items-center justify-center text-xl shadow transition ${
            videoOff ? 'bg-red-500 text-white' : 'bg-white border-2 border-gray-200 text-gray-700 hover:bg-gray-100'
          }`}
          title={videoOff ? 'Turn on camera' : 'Turn off camera'}
        >
          {videoOff ? '📵' : '📹'}
        </button>

        <button
          onClick={endCall}
          className="w-14 h-14 rounded-full bg-red-600 text-white flex items-center justify-center text-xl shadow hover:bg-red-700 transition"
          title="End call"
        >
          📵
        </button>
      </div>

      <p className="text-center text-xs text-gray-400 mt-4">
        Share your screen or discuss your experience with the HR team.
      </p>
    </div>
  )
}
