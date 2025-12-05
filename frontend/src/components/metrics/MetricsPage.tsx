'use client'

import { useState, useEffect } from 'react'
import { metricsApi, runsApi } from '@/lib/api'
import type { Metric, Run } from '@/types'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { Search, Filter } from 'lucide-react'

export function MetricsPage() {
  const [metrics, setMetrics] = useState<Metric[]>([])
  const [runs, setRuns] = useState<Run[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedRun, setSelectedRun] = useState<string>('')
  const [selectedMetric, setSelectedMetric] = useState<string>('')

  useEffect(() => {
    fetchRuns()
  }, [])

  useEffect(() => {
    if (selectedRun) {
      fetchMetrics()
    }
  }, [selectedRun, selectedMetric])

  const fetchRuns = async () => {
    try {
      const data = await runsApi.getAll({ limit: 100 })
      setRuns(data.runs)
      if (data.runs.length > 0 && !selectedRun) {
        setSelectedRun(data.runs[0].id)
      }
    } catch (error) {
      console.error('Failed to fetch runs:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchMetrics = async () => {
    try {
      const params: any = { run_id: selectedRun, limit: 1000 }
      if (selectedMetric) {
        params.metric_name = selectedMetric
      }
      const data = await metricsApi.getAll(params)
      setMetrics(data.metrics)
    } catch (error) {
      console.error('Failed to fetch metrics:', error)
    }
  }

  // Group metrics by name for charting
  const metricsByName = metrics.reduce((acc, metric) => {
    if (!acc[metric.metric_name]) {
      acc[metric.metric_name] = []
    }
    acc[metric.metric_name].push({
      step: metric.step,
      value: metric.metric_value,
      timestamp: metric.timestamp,
    })
    return acc
  }, {} as Record<string, Array<{ step: number; value?: number; timestamp: string }>>)

  const uniqueMetricNames = Array.from(new Set(metrics.map(m => m.metric_name)))

  if (loading) {
    return (
      <div className="p-8">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Metrics</h1>
        <p className="text-gray-600 mt-2">Visualize and analyze your experiment metrics</p>
      </div>

      {/* Filters */}
      <div className="mb-6 flex items-center space-x-4">
        <div className="flex-1 max-w-md">
          <label className="block text-sm font-medium text-gray-700 mb-2">Select Run</label>
          <select
            value={selectedRun}
            onChange={(e) => setSelectedRun(e.target.value)}
            className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">Select a run...</option>
            {runs.map((run) => (
              <option key={run.id} value={run.id}>
                {run.name || run.run_id}
              </option>
            ))}
          </select>
        </div>
        {selectedRun && uniqueMetricNames.length > 0 && (
          <div className="flex-1 max-w-md">
            <label className="block text-sm font-medium text-gray-700 mb-2">Filter Metric</label>
            <select
              value={selectedMetric}
              onChange={(e) => setSelectedMetric(e.target.value)}
              className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="">All Metrics</option>
              {uniqueMetricNames.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Charts */}
      {!selectedRun ? (
        <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
          <p className="text-gray-600">Select a run to view metrics</p>
        </div>
      ) : metrics.length === 0 ? (
        <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
          <p className="text-gray-600">No metrics found for this run</p>
        </div>
      ) : (
        <div className="space-y-6">
          {Object.entries(metricsByName)
            .filter(([name]) => !selectedMetric || name === selectedMetric)
            .map(([name, data]) => (
              <div key={name} className="bg-white rounded-lg border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">{name}</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={data.sort((a, b) => a.step - b.step)}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="step" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line
                      type="monotone"
                      dataKey="value"
                      stroke="#0ea5e9"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            ))}
        </div>
      )}
    </div>
  )
}

