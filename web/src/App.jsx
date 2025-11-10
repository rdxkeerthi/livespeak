import React, { useState, useEffect } from 'react'
import { Mic, MicOff, Upload, Settings, Activity, Globe, Zap } from 'lucide-react'
import TranscriptionPanel from './components/TranscriptionPanel'
import MetricsPanel from './components/MetricsPanel'
import LanguageSelector from './components/LanguageSelector'
import AudioUploader from './components/AudioUploader'
import PerformanceChart from './components/PerformanceChart'

function App() {
  const [isRecording, setIsRecording] = useState(false)
  const [transcription, setTranscription] = useState('')
  const [selectedLanguage, setSelectedLanguage] = useState('en')
  const [metrics, setMetrics] = useState({
    latency: 0,
    wer: 0,
    rtf: 0,
    activeStreams: 0
  })
  const [audioStream, setAudioStream] = useState(null)
  const [websocket, setWebsocket] = useState(null)

  useEffect(() => {
    // Fetch metrics periodically
    const interval = setInterval(fetchMetrics, 2000)
    return () => clearInterval(interval)
  }, [])

  const fetchMetrics = async () => {
    try {
      const response = await fetch('/api/metrics')
      const data = await response.json()
      setMetrics({
        latency: data.avg_latency_ms || 0,
        wer: data.avg_wer || 0,
        rtf: data.avg_rtf || 0,
        activeStreams: data.active_streams || 0
      })
    } catch (error) {
      console.error('Failed to fetch metrics:', error)
    }
  }

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      setAudioStream(stream)
      setIsRecording(true)

      // Connect to WebSocket
      const ws = new WebSocket('ws://localhost:8001/ws/stream')
      
      ws.onopen = () => {
        console.log('WebSocket connected')
      }

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data)
        if (data.text) {
          setTranscription(prev => prev + ' ' + data.text)
        }
      }

      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
      }

      setWebsocket(ws)

      // Process audio stream
      const audioContext = new AudioContext({ sampleRate: 16000 })
      const source = audioContext.createMediaStreamSource(stream)
      const processor = audioContext.createScriptProcessor(4096, 1, 1)

      processor.onaudioprocess = (e) => {
        if (ws.readyState === WebSocket.OPEN) {
          const audioData = e.inputBuffer.getChannelData(0)
          ws.send(audioData.buffer)
        }
      }

      source.connect(processor)
      processor.connect(audioContext.destination)

    } catch (error) {
      console.error('Failed to start recording:', error)
      alert('Failed to access microphone. Please check permissions.')
    }
  }

  const stopRecording = () => {
    if (audioStream) {
      audioStream.getTracks().forEach(track => track.stop())
      setAudioStream(null)
    }
    if (websocket) {
      websocket.close()
      setWebsocket(null)
    }
    setIsRecording(false)
  }

  const handleFileUpload = async (file) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('language', selectedLanguage)

    try {
      const response = await fetch('/api/transcribe', {
        method: 'POST',
        body: formData
      })
      const data = await response.json()
      setTranscription(data.text)
    } catch (error) {
      console.error('Transcription failed:', error)
      alert('Transcription failed. Please try again.')
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Zap className="w-8 h-8 text-blue-600" />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">LiveSpeak</h1>
                <p className="text-sm text-gray-600">AI-Based Live Event Captioning</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Activity className="w-4 h-4" />
                <span>Latency: {metrics.latency.toFixed(0)}ms</span>
              </div>
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Globe className="w-4 h-4" />
                <span>{metrics.activeStreams} Active Streams</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Panel - Controls */}
          <div className="lg:col-span-1 space-y-6">
            {/* Language Selection */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center">
                <Globe className="w-5 h-5 mr-2 text-blue-600" />
                Language Selection
              </h2>
              <LanguageSelector
                selectedLanguage={selectedLanguage}
                onLanguageChange={setSelectedLanguage}
              />
            </div>

            {/* Recording Controls */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center">
                <Mic className="w-5 h-5 mr-2 text-blue-600" />
                Live Recording
              </h2>
              <button
                onClick={isRecording ? stopRecording : startRecording}
                className={`w-full py-3 px-4 rounded-lg font-medium transition-colors flex items-center justify-center space-x-2 ${
                  isRecording
                    ? 'bg-red-600 hover:bg-red-700 text-white'
                    : 'bg-blue-600 hover:bg-blue-700 text-white'
                }`}
              >
                {isRecording ? (
                  <>
                    <MicOff className="w-5 h-5" />
                    <span>Stop Recording</span>
                  </>
                ) : (
                  <>
                    <Mic className="w-5 h-5" />
                    <span>Start Recording</span>
                  </>
                )}
              </button>
              {isRecording && (
                <div className="mt-4 flex items-center justify-center space-x-2 text-red-600">
                  <div className="w-3 h-3 bg-red-600 rounded-full animate-pulse"></div>
                  <span className="text-sm font-medium">Recording...</span>
                </div>
              )}
            </div>

            {/* File Upload */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center">
                <Upload className="w-5 h-5 mr-2 text-blue-600" />
                Upload Audio
              </h2>
              <AudioUploader onFileUpload={handleFileUpload} />
            </div>

            {/* Metrics */}
            <MetricsPanel metrics={metrics} />
          </div>

          {/* Right Panel - Transcription & Charts */}
          <div className="lg:col-span-2 space-y-6">
            {/* Transcription Display */}
            <TranscriptionPanel transcription={transcription} />

            {/* Performance Charts */}
            <PerformanceChart metrics={metrics} />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p>LiveSpeak v1.0.0 - AI-driven, real-time speech recognition framework</p>
            <p className="mt-1">Supporting Hindi, Tamil, Telugu, Malayalam, Kannada, Bengali, Marathi, and English</p>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
