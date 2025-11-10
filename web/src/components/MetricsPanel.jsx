import React from 'react'
import { Activity, Zap, AlertCircle, TrendingUp } from 'lucide-react'

function MetricsPanel({ metrics }) {
  const getLatencyColor = (latency) => {
    if (latency < 200) return 'text-green-600 bg-green-50'
    if (latency < 300) return 'text-yellow-600 bg-yellow-50'
    return 'text-red-600 bg-red-50'
  }

  const getRTFColor = (rtf) => {
    if (rtf < 0.5) return 'text-green-600 bg-green-50'
    if (rtf < 1.0) return 'text-yellow-600 bg-yellow-50'
    return 'text-red-600 bg-red-50'
  }

  const getWERColor = (wer) => {
    if (wer < 0.05) return 'text-green-600 bg-green-50'
    if (wer < 0.10) return 'text-yellow-600 bg-yellow-50'
    return 'text-red-600 bg-red-50'
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-lg font-semibold mb-4 flex items-center">
        <Activity className="w-5 h-5 mr-2 text-blue-600" />
        Performance Metrics
      </h2>
      
      <div className="space-y-4">
        {/* Latency */}
        <div className={`p-4 rounded-lg ${getLatencyColor(metrics.latency)}`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Zap className="w-4 h-4" />
              <span className="text-sm font-medium">Latency</span>
            </div>
            <span className="text-2xl font-bold">{metrics.latency.toFixed(0)}ms</span>
          </div>
          <div className="mt-1 text-xs opacity-75">
            Target: &lt; 300ms
          </div>
        </div>

        {/* Real-Time Factor */}
        <div className={`p-4 rounded-lg ${getRTFColor(metrics.rtf)}`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <TrendingUp className="w-4 h-4" />
              <span className="text-sm font-medium">Real-Time Factor</span>
            </div>
            <span className="text-2xl font-bold">{metrics.rtf.toFixed(2)}x</span>
          </div>
          <div className="mt-1 text-xs opacity-75">
            {metrics.rtf < 1.0 ? 'Faster than real-time' : 'Slower than real-time'}
          </div>
        </div>

        {/* Word Error Rate */}
        <div className={`p-4 rounded-lg ${getWERColor(metrics.wer)}`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <AlertCircle className="w-4 h-4" />
              <span className="text-sm font-medium">Word Error Rate</span>
            </div>
            <span className="text-2xl font-bold">{(metrics.wer * 100).toFixed(1)}%</span>
          </div>
          <div className="mt-1 text-xs opacity-75">
            Target: &lt; 5%
          </div>
        </div>

        {/* Active Streams */}
        <div className="p-4 rounded-lg bg-blue-50 text-blue-600">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Activity className="w-4 h-4" />
              <span className="text-sm font-medium">Active Streams</span>
            </div>
            <span className="text-2xl font-bold">{metrics.activeStreams}</span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default MetricsPanel
