import React, { useRef, useEffect } from 'react'
import { FileText, Copy, Download } from 'lucide-react'

function TranscriptionPanel({ transcription }) {
  const textRef = useRef(null)

  useEffect(() => {
    // Auto-scroll to bottom when new text arrives
    if (textRef.current) {
      textRef.current.scrollTop = textRef.current.scrollHeight
    }
  }, [transcription])

  const copyToClipboard = () => {
    navigator.clipboard.writeText(transcription)
    alert('Transcription copied to clipboard!')
  }

  const downloadTranscription = () => {
    const element = document.createElement('a')
    const file = new Blob([transcription], { type: 'text/plain' })
    element.href = URL.createObjectURL(file)
    element.download = `transcription_${Date.now()}.txt`
    document.body.appendChild(element)
    element.click()
    document.body.removeChild(element)
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold flex items-center">
          <FileText className="w-5 h-5 mr-2 text-blue-600" />
          Live Transcription
        </h2>
        <div className="flex space-x-2">
          <button
            onClick={copyToClipboard}
            disabled={!transcription}
            className="p-2 text-gray-600 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            title="Copy to clipboard"
          >
            <Copy className="w-4 h-4" />
          </button>
          <button
            onClick={downloadTranscription}
            disabled={!transcription}
            className="p-2 text-gray-600 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            title="Download transcription"
          >
            <Download className="w-4 h-4" />
          </button>
        </div>
      </div>
      
      <div
        ref={textRef}
        className="min-h-[400px] max-h-[600px] overflow-y-auto p-4 bg-gray-50 rounded-lg border border-gray-200"
      >
        {transcription ? (
          <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">
            {transcription}
          </p>
        ) : (
          <p className="text-gray-400 italic text-center mt-20">
            Start recording or upload an audio file to see transcription here...
          </p>
        )}
      </div>

      {transcription && (
        <div className="mt-4 text-sm text-gray-600">
          <span>Words: {transcription.split(/\s+/).filter(w => w.length > 0).length}</span>
          <span className="mx-2">•</span>
          <span>Characters: {transcription.length}</span>
        </div>
      )}
    </div>
  )
}

export default TranscriptionPanel
