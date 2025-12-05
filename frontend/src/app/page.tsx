import { DashboardOverview } from '@/components/dashboard/DashboardOverview'

export default function Home() {
  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Overview of your ML experiments and projects</p>
      </div>
      <DashboardOverview />
    </div>
  )
}

