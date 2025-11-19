import CMAForm from '@/components/CMAForm'
import Link from 'next/link'

export default function Home() {
  return (
    <main className="min-h-screen p-8 bg-gray-900">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-4xl font-bold mb-2 text-white">
              CMA Automation System
            </h1>
            <p className="text-gray-400">
              Fill out the Comparative Market Analysis form below
            </p>
          </div>
          <Link
            href="/cma"
            className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white font-semibold rounded-md transition-colors"
          >
            View Saved CMAs
          </Link>
        </div>
        <CMAForm />
      </div>
    </main>
  )
}

