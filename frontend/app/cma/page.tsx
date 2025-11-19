'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'

interface Property {
  id: string
  cma_id: string
  role: string
  label: string | null
  mls_number: string | null
  address: string | null
  city: string | null
  state: string | null
  zip_code: string | null
  bedrooms: number | null
  bathrooms: number | null
  sqft: number | null
  year_built: number | null
  list_price: number | null
  sale_price: number | null
  price_per_sqft: number | null
  dom: number | null
}

interface CMARecord {
  id: string
  agent_name: string
  agent_license: string | null
  client_name: string | null
  title: string | null
  created_at: string
  summary_json: any
  properties: Property[]
}

export default function CMAListPage() {
  const [cmas, setCmas] = useState<CMARecord[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [agentFilter, setAgentFilter] = useState('')

  useEffect(() => {
    fetchCMAs()
  }, [agentFilter])

  const fetchCMAs = async () => {
    setLoading(true)
    setError(null)
    try {
      const url = agentFilter
        ? `http://localhost:8000/cma/?agent_name=${encodeURIComponent(agentFilter)}`
        : 'http://localhost:8000/cma/'
      const response = await fetch(url)
      if (!response.ok) {
        throw new Error('Failed to fetch CMAs')
      }
      const data = await response.json()
      setCmas(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleExportJSON = async (cmaId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/cma/${cmaId}/export/json`)
      if (!response.ok) throw new Error('Export failed')
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `cma_${cmaId}.json`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (err) {
      alert('Failed to export JSON: ' + (err instanceof Error ? err.message : 'Unknown error'))
    }
  }

  const handleExportPDF = async (cmaId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/cma/${cmaId}/export/pdf`)
      
      if (!response.ok) {
        const errorText = await response.text()
        let errorMessage = 'Export failed'
        try {
          const errorData = JSON.parse(errorText)
          errorMessage = errorData.detail || errorMessage
        } catch {
          errorMessage = errorText || errorMessage
        }
        throw new Error(errorMessage)
      }
      
      // Check content type
      const contentType = response.headers.get('content-type')
      if (!contentType || !contentType.includes('application/pdf')) {
        const text = await response.text()
        throw new Error(`Server returned ${contentType || 'unknown type'} instead of PDF. Response: ${text.substring(0, 200)}`)
      }
      
      const blob = await response.blob()
      
      // Verify it's actually a PDF
      if (blob.size < 100) {
        throw new Error(`PDF file is too small (${blob.size} bytes) - likely invalid`)
      }
      
      // Check if blob starts with PDF header
      const firstBytes = await blob.slice(0, 4).arrayBuffer()
      const header = new Uint8Array(firstBytes)
      const pdfHeader = [0x25, 0x50, 0x44, 0x46] // %PDF
      const isPdf = header.every((byte, i) => byte === pdfHeader[i])
      
      if (!isPdf) {
        throw new Error('Downloaded file does not appear to be a valid PDF')
      }
      
      // Create download link
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `cma_${cmaId}.pdf`
      a.style.display = 'none'
      document.body.appendChild(a)
      a.click()
      
      // Cleanup
      setTimeout(() => {
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }, 100)
    } catch (err) {
      console.error('PDF export error:', err)
      alert('Failed to export PDF: ' + (err instanceof Error ? err.message : 'Unknown error'))
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  return (
    <main className="min-h-screen p-8 bg-gray-900">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">Saved CMAs</h1>
            <p className="text-gray-400">View and manage your Comparative Market Analysis records</p>
          </div>
          <Link
            href="/"
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-md transition-colors"
          >
            Create New CMA
          </Link>
        </div>

        {/* Filter */}
        <div className="mb-6">
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <label className="block text-sm font-medium mb-2 text-gray-300">
              Filter by Agent Name
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={agentFilter}
                onChange={(e) => setAgentFilter(e.target.value)}
                placeholder="Enter agent name..."
                className="flex-1 px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              {agentFilter && (
                <button
                  onClick={() => setAgentFilter('')}
                  className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-md"
                >
                  Clear
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <p className="text-gray-400">Loading CMAs...</p>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="bg-red-900/50 border border-red-700 text-red-200 px-4 py-3 rounded-md mb-6">
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* CMA List */}
        {!loading && !error && (
          <>
            {cmas.length === 0 ? (
              <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
                <p className="text-gray-400 text-lg mb-4">No CMAs found</p>
                <Link
                  href="/"
                  className="inline-block px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-md transition-colors"
                >
                  Create Your First CMA
                </Link>
              </div>
            ) : (
              <div className="space-y-4">
                {cmas.map((cma) => {
                  const subject = cma.properties.find((p) => p.role === 'subject')
                  const comparables = cma.properties.filter((p) => p.role === 'comp')
                  
                  return (
                    <div
                      key={cma.id}
                      className="bg-gray-800 rounded-lg p-6 border border-gray-700 hover:border-gray-600 transition-colors"
                    >
                      <div className="flex justify-between items-start mb-4">
                        <div>
                          <h2 className="text-2xl font-semibold text-white mb-2">
                            {cma.title || 'Untitled CMA'}
                          </h2>
                          <div className="text-sm text-gray-400 space-y-1">
                            <p>
                              <strong>Agent:</strong> {cma.agent_name}
                              {cma.agent_license && ` (License: ${cma.agent_license})`}
                            </p>
                            {cma.client_name && (
                              <p>
                                <strong>Client:</strong> {cma.client_name}
                              </p>
                            )}
                            <p>
                              <strong>Created:</strong> {formatDate(cma.created_at)}
                            </p>
                            <p>
                              <strong>ID:</strong> <span className="font-mono text-xs">{cma.id}</span>
                            </p>
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleExportJSON(cma.id)}
                            className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-sm font-semibold rounded-md transition-colors"
                          >
                            Export JSON
                          </button>
                          <button
                            onClick={() => handleExportPDF(cma.id)}
                            className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-sm font-semibold rounded-md transition-colors"
                          >
                            Export PDF
                          </button>
                        </div>
                      </div>

                      {/* Subject Property Summary */}
                      {subject && (
                        <div className="mb-4 p-4 bg-gray-900 rounded-md">
                          <h3 className="text-lg font-semibold text-blue-400 mb-2">Subject Property</h3>
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                            {subject.address && (
                              <div>
                                <span className="text-gray-400">Address:</span>{' '}
                                <span className="text-white">{subject.address}</span>
                              </div>
                            )}
                            {subject.mls_number && (
                              <div>
                                <span className="text-gray-400">MLS #:</span>{' '}
                                <span className="text-white">{subject.mls_number}</span>
                              </div>
                            )}
                            {subject.list_price && (
                              <div>
                                <span className="text-gray-400">List Price:</span>{' '}
                                <span className="text-white">${subject.list_price.toLocaleString()}</span>
                              </div>
                            )}
                            {subject.sqft && (
                              <div>
                                <span className="text-gray-400">Sq Ft:</span>{' '}
                                <span className="text-white">{subject.sqft.toLocaleString()}</span>
                              </div>
                            )}
                            {subject.bedrooms && (
                              <div>
                                <span className="text-gray-400">Bedrooms:</span>{' '}
                                <span className="text-white">{subject.bedrooms}</span>
                              </div>
                            )}
                            {subject.bathrooms && (
                              <div>
                                <span className="text-gray-400">Bathrooms:</span>{' '}
                                <span className="text-white">{subject.bathrooms}</span>
                              </div>
                            )}
                            {subject.price_per_sqft && (
                              <div>
                                <span className="text-gray-400">Price/SqFt:</span>{' '}
                                <span className="text-white">${subject.price_per_sqft.toFixed(2)}</span>
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {/* Comparables Summary */}
                      {comparables.length > 0 && (
                        <div>
                          <h3 className="text-lg font-semibold text-blue-400 mb-2">
                            Comparables ({comparables.length})
                          </h3>
                          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            {comparables.map((comp, idx) => (
                              <div key={comp.id} className="p-3 bg-gray-900 rounded-md text-sm">
                                <div className="font-semibold text-white mb-2">{comp.label || `Comp ${idx + 1}`}</div>
                                <div className="space-y-1 text-gray-300">
                                  {comp.address && <div>📍 {comp.address}</div>}
                                  {comp.sale_price && (
                                    <div>💰 ${comp.sale_price.toLocaleString()}</div>
                                  )}
                                  {comp.sqft && <div>📐 {comp.sqft.toLocaleString()} sqft</div>}
                                  {comp.price_per_sqft && (
                                    <div>📊 ${comp.price_per_sqft.toFixed(2)}/sqft</div>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            )}
          </>
        )}
      </div>
    </main>
  )
}

