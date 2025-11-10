import React, { useState, useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { BarChart2 } from 'lucide-react'

function PerformanceChart({ metrics }) {
  const [chartData, setChartData] = useState([])

  useEffect(() => {
    // Add new data point
    const timestamp = new Date().toLocaleTimeString()
    const newDataPoint = {
      time: timestamp,
      latency: metrics.latency,
      rtf: metrics.rtf * 100, // Scale for visibility
      wer: metrics.wer * 100
    }

    setChartData(prev => {
      const updated = [...prev, newDataPoint]
      // Keep last 20 data points
      return updated.slice(-20)
    })
  }, [metrics])

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-lg font-semibold mb-4 flex items-center">
        <BarChart2 className="w-5 h-5 mr-2 text-blue-600" />
        Performance Trends
      </h2>
      
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="time" 
            tick={{ fontSize: 12 }}
            interval="preserveStartEnd"
          />
          <YAxis tick={{ fontSize: 12 }} />
          <Tooltip />
          <Legend />
          <Line 
            type="monotone" 
            dataKey="latency" 
            stroke="#3b82f6" 
            name="Latency (ms)"
            strokeWidth={2}
          />
          <Line 
            type="monotone" 
            dataKey="rtf" 
            stroke="#10b981" 
            name="RTF (x100)"
            strokeWidth={2}
          />
          <Line 
            type="monotone" 
            dataKey="wer" 
            stroke="#f59e0b" 
            name="WER (%)"
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>

      <div className="mt-4 grid grid-cols-3 gap-4 text-center">
        <div className="p-3 bg-blue-50 rounded-lg">
          <div className="text-xs text-blue-600 font-medium">Avg Latency</div>
          <div className="text-lg font-bold text-blue-700">
            {chartData.length > 0 
              ? (chartData.reduce((sum, d) => sum + d.latency, 0) / chartData.length).toFixed(0)
              : 0}ms
          </div>
        </div>
        <div className="p-3 bg-green-50 rounded-lg">
          <div className="text-xs text-green-600 font-medium">Avg RTF</div>
          <div className="text-lg font-bold text-green-700">
            {chartData.length > 0 
              ? (chartData.reduce((sum, d) => sum + d.rtf, 0) / chartData.length / 100).toFixed(2)
              : 0}x
          </div>
        </div>
        <div className="p-3 bg-yellow-50 rounded-lg">
          <div className="text-xs text-yellow-600 font-medium">Avg WER</div>
          <div className="text-lg font-bold text-yellow-700">
            {chartData.length > 0 
              ? (chartData.reduce((sum, d) => sum + d.wer, 0) / chartData.length).toFixed(1)
              : 0}%
          </div>
        </div>
      </div>
    </div>
  )
}

export default PerformanceChart
