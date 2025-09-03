'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { 
  EnvelopeIcon, 
  UserGroupIcon, 
  ChartBarIcon, 
  Cog6ToothIcon 
} from '@heroicons/react/24/outline'
import { useAuth } from '@/contexts/AuthContext'

export default function Home() {
  const { isAuthenticated, loading } = useAuth()
  const router = useRouter()

  useEffect(() => {
    if (!loading) {
      if (isAuthenticated) {
        router.push('/dashboard')
      } else {
        router.push('/login')
      }
    }
  }, [isAuthenticated, loading, router])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <EnvelopeIcon className="h-8 w-8 text-indigo-600 mr-3" />
              <h1 className="text-2xl font-bold text-gray-900">MailCourier</h1>
            </div>
            <nav className="flex space-x-8">
              <Link href="/campaigns" className="text-gray-600 hover:text-indigo-600 font-medium">
                Campaigns
              </Link>
              <Link href="/subscribers" className="text-gray-600 hover:text-indigo-600 font-medium">
                Subscribers
              </Link>
              <Link href="/analytics" className="text-gray-600 hover:text-indigo-600 font-medium">
                Analytics
              </Link>
              <Link href="/settings" className="text-gray-600 hover:text-indigo-600 font-medium">
                Settings
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Welcome Section */}
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            Welcome to MailCourier
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Your modern email marketing platform. Create, send, and track email campaigns with ease.
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center">
              <EnvelopeIcon className="h-8 w-8 text-blue-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Campaigns</p>
                <p className="text-2xl font-bold text-gray-900">12</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center">
              <UserGroupIcon className="h-8 w-8 text-green-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Subscribers</p>
                <p className="text-2xl font-bold text-gray-900">1,234</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center">
              <ChartBarIcon className="h-8 w-8 text-purple-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Open Rate</p>
                <p className="text-2xl font-bold text-gray-900">24.5%</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center">
              <Cog6ToothIcon className="h-8 w-8 text-orange-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Active Lists</p>
                <p className="text-2xl font-bold text-gray-900">8</p>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow-md p-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-6">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <Link 
              href="/campaigns/new" 
              className="bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg p-6 text-center transition-colors"
            >
              <EnvelopeIcon className="h-12 w-12 mx-auto mb-4" />
              <h4 className="text-lg font-semibold mb-2">Create Campaign</h4>
              <p className="text-indigo-100">Start a new email campaign</p>
            </Link>
            
            <Link 
              href="/subscribers/import" 
              className="bg-green-600 hover:bg-green-700 text-white rounded-lg p-6 text-center transition-colors"
            >
              <UserGroupIcon className="h-12 w-12 mx-auto mb-4" />
              <h4 className="text-lg font-semibold mb-2">Import Subscribers</h4>
              <p className="text-green-100">Add new subscribers to your lists</p>
            </Link>
            
            <Link 
              href="/analytics" 
              className="bg-purple-600 hover:bg-purple-700 text-white rounded-lg p-6 text-center transition-colors"
            >
              <ChartBarIcon className="h-12 w-12 mx-auto mb-4" />
              <h4 className="text-lg font-semibold mb-2">View Analytics</h4>
              <p className="text-purple-100">Check your campaign performance</p>
            </Link>
          </div>
        </div>
      </main>
    </div>
  )
}