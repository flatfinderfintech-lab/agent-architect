import LocationAnalyzerChat from '@/components/LocationAnalyzerChat'

export default function Home() {
  return (
    <main className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-gray-900">Location Analyzer</h1>
          <p className="mt-2 text-gray-600">Deep analysis of neighborhood safety, amenities, transit, and livability</p>
        </div>
        <LocationAnalyzerChat />
      </div>
    </main>
  )
}
