'use client'

import React, { useState, useEffect } from 'react'
import Link from 'next/link'
import { 
  PlusIcon,
  MagnifyingGlassIcon,
  PencilIcon,
  TrashIcon,
  RocketLaunchIcon,
  ArrowUpTrayIcon,
  UserGroupIcon,
  CheckCircleIcon,
  XCircleIcon,
  ChevronLeftIcon,
  ChevronRightIcon
} from '@heroicons/react/24/outline'
import EmptyPlaceholder from '@/components/EmptyPlaceholder'

interface List {
  id: number
  name: string
  type: 'public' | 'private'
  optin: 'single' | 'double'
  tags: string[]
  subscriberCount: number
  subscriberStatuses: {
    confirmed: number
    unconfirmed: number
    unsubscribed: number
  }
  createdAt: string
  updatedAt: string
}

interface ListsResponse {
  results: List[]
  total: number
  perPage: number
  page: number
}

const ListsPage: React.FC = () => {
  const [lists, setLists] = useState<ListsResponse>({
    results: [],
    total: 0,
    perPage: 20,
    page: 1
  })
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [sortField, setSortField] = useState('createdAt')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editingList, setEditingList] = useState<List | null>(null)
  const [isEditing, setIsEditing] = useState(false)

  // Mock data for development
  const mockLists: List[] = [
    {
      id: 1,
      name: 'Newsletter Subscribers',
      type: 'public',
      optin: 'double',
      tags: ['newsletter', 'weekly'],
      subscriberCount: 1250,
      subscriberStatuses: {
        confirmed: 1200,
        unconfirmed: 30,
        unsubscribed: 20
      },
      createdAt: '2024-01-15T10:00:00Z',
      updatedAt: '2024-01-20T15:30:00Z'
    },
    {
      id: 2,
      name: 'Product Updates',
      type: 'public',
      optin: 'single',
      tags: ['product', 'updates'],
      subscriberCount: 850,
      subscriberStatuses: {
        confirmed: 800,
        unconfirmed: 0,
        unsubscribed: 50
      },
      createdAt: '2024-01-10T09:00:00Z',
      updatedAt: '2024-01-18T12:00:00Z'
    },
    {
      id: 3,
      name: 'VIP Customers',
      type: 'private',
      optin: 'double',
      tags: ['vip', 'exclusive'],
      subscriberCount: 125,
      subscriberStatuses: {
        confirmed: 120,
        unconfirmed: 3,
        unsubscribed: 2
      },
      createdAt: '2024-01-05T14:00:00Z',
      updatedAt: '2024-01-19T16:45:00Z'
    }
  ]

  useEffect(() => {
    fetchLists()
  }, [currentPage, sortField, sortOrder])

  const fetchLists = async () => {
    setLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 500))
      
      let filteredLists = mockLists
      if (searchQuery) {
        filteredLists = mockLists.filter(list => 
          list.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          list.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()))
        )
      }

      // Sort lists
      filteredLists.sort((a, b) => {
        const aValue = a[sortField as keyof List]
        const bValue = b[sortField as keyof List]
        
        if (sortOrder === 'asc') {
          return aValue > bValue ? 1 : -1
        } else {
          return aValue < bValue ? 1 : -1
        }
      })

      setLists({
        results: filteredLists,
        total: filteredLists.length,
        perPage: 20,
        page: currentPage
      })
    } catch (error) {
      console.error('Error fetching lists:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    setCurrentPage(1)
    fetchLists()
  }

  const handleSort = (field: string) => {
    if (sortField === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortField(field)
      setSortOrder('asc')
    }
  }

  const showNewForm = () => {
    setEditingList(null)
    setIsEditing(false)
    setIsModalOpen(true)
  }

  const showEditForm = (list: List) => {
    setEditingList(list)
    setIsEditing(true)
    setIsModalOpen(true)
  }

  const handleDelete = (list: List) => {
    if (confirm(`Are you sure you want to delete "${list.name}"?`)) {
      // Simulate delete API call
      console.log('Deleting list:', list.id)
      fetchLists()
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getTypeColor = (type: string) => {
    return type === 'public' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'
  }

  const getOptinColor = (optin: string) => {
    return optin === 'double' ? 'bg-purple-100 text-purple-800' : 'bg-gray-100 text-gray-800'
  }

  const filterStatuses = (list: List) => {
    const statuses = { ...list.subscriberStatuses }
    if (list.optin === 'single') {
      delete statuses.unconfirmed
    }
    return statuses
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              Lists
              {lists.total > 0 && (
                <span className="text-gray-500 ml-2">({lists.total})</span>
              )}
            </h1>
          </div>
          <button
            onClick={showNewForm}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium transition-colors flex items-center"
          >
            <PlusIcon className="h-5 w-5 mr-2" />
            New List
          </button>
        </div>

        {/* Search */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <form onSubmit={handleSearch} className="flex gap-4">
            <div className="flex-1">
              <div className="relative">
                <MagnifyingGlassIcon className="absolute left-3 top-2.5 h-5 w-5 text-gray-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search lists..."
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
            </div>
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg font-medium transition-colors flex items-center"
            >
              <MagnifyingGlassIcon className="h-5 w-5 mr-2" />
              Search
            </button>
          </form>
        </div>

        {/* Table */}
        <div className="bg-white rounded-lg shadow-md overflow-hidden">
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
          ) : lists.results.length === 0 ? (
            <EmptyPlaceholder 
              icon={UserGroupIcon}
              label="No lists found"
              description="Create your first mailing list to get started with email campaigns."
            >
              <button
                onClick={showNewForm}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium transition-colors flex items-center"
              >
                <PlusIcon className="h-5 w-5 mr-2" />
                Create List
              </button>
            </EmptyPlaceholder>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th 
                      className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                      onClick={() => handleSort('name')}
                    >
                      Name
                      {sortField === 'name' && (
                        <span className="ml-1">{sortOrder === 'asc' ? '↑' : '↓'}</span>
                      )}
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Type
                    </th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Subscribers
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status Breakdown
                    </th>
                    <th 
                      className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                      onClick={() => handleSort('createdAt')}
                    >
                      Created
                      {sortField === 'createdAt' && (
                        <span className="ml-1">{sortOrder === 'asc' ? '↑' : '↓'}</span>
                      )}
                    </th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {lists.results.map((list) => (
                    <tr key={list.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div>
                          <button
                            onClick={() => showEditForm(list)}
                            className="text-blue-600 hover:text-blue-900 font-medium"
                          >
                            {list.name}
                          </button>
                          {list.tags.length > 0 && (
                            <div className="flex flex-wrap gap-1 mt-1">
                              {list.tags.map((tag) => (
                                <span
                                  key={tag}
                                  className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-800"
                                >
                                  {tag}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex flex-col gap-1">
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getTypeColor(list.type)}`}>
                            {list.type}
                          </span>
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getOptinColor(list.optin)}`}>
                            {list.optin === 'double' ? (
                              <CheckCircleIcon className="h-3 w-3 mr-1" />
                            ) : (
                              <XCircleIcon className="h-3 w-3 mr-1" />
                            )}
                            {list.optin} opt-in
                          </span>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-center">
                        <Link
                          href={`/subscribers?list_id=${list.id}`}
                          className="text-blue-600 hover:text-blue-900 font-medium"
                        >
                          {list.subscriberCount.toLocaleString()}
                          <div className="text-xs text-gray-500">view</div>
                        </Link>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm space-y-1">
                          {Object.entries(filterStatuses(list)).map(([status, count]) => (
                            <div key={status} className="flex justify-between">
                              <span className="text-gray-600 capitalize">{status}:</span>
                              <Link
                                href={`/subscribers?list_id=${list.id}&status=${status}`}
                                className={`font-medium ${
                                  status === 'confirmed' ? 'text-green-600 hover:text-green-900' :
                                  status === 'unconfirmed' ? 'text-yellow-600 hover:text-yellow-900' :
                                  'text-red-600 hover:text-red-900'
                                }`}
                              >
                                {count}
                              </Link>
                            </div>
                          ))}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {formatDate(list.createdAt)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <div className="flex items-center justify-end space-x-2">
                          <Link
                            href={`/campaigns/new?list_id=${list.id}`}
                            className="text-green-600 hover:text-green-900 p-1 rounded"
                            title="Create Campaign"
                          >
                            <RocketLaunchIcon className="h-4 w-4" />
                          </Link>
                          <button
                            onClick={() => showEditForm(list)}
                            className="text-blue-600 hover:text-blue-900 p-1 rounded"
                            title="Edit"
                          >
                            <PencilIcon className="h-4 w-4" />
                          </button>
                          <Link
                            href={`/subscribers/import?list_id=${list.id}`}
                            className="text-purple-600 hover:text-purple-900 p-1 rounded"
                            title="Import Subscribers"
                          >
                            <ArrowUpTrayIcon className="h-4 w-4" />
                          </Link>
                          <button
                            onClick={() => handleDelete(list)}
                            className="text-red-600 hover:text-red-900 p-1 rounded"
                            title="Delete"
                          >
                            <TrashIcon className="h-4 w-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Pagination */}
        {lists.total > lists.perPage && (
          <div className="flex items-center justify-between mt-6">
            <div className="text-sm text-gray-700">
              Showing {((currentPage - 1) * lists.perPage) + 1} to {Math.min(currentPage * lists.perPage, lists.total)} of {lists.total} results
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                disabled={currentPage === 1}
                className="p-2 border border-gray-300 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
              >
                <ChevronLeftIcon className="h-5 w-5" />
              </button>
              <span className="px-4 py-2 text-sm font-medium">
                Page {currentPage} of {Math.ceil(lists.total / lists.perPage)}
              </span>
              <button
                onClick={() => setCurrentPage(Math.min(Math.ceil(lists.total / lists.perPage), currentPage + 1))}
                disabled={currentPage >= Math.ceil(lists.total / lists.perPage)}
                className="p-2 border border-gray-300 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
              >
                <ChevronRightIcon className="h-5 w-5" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modal placeholder - you would implement the actual modal component */}
      {isModalOpen && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h3 className="text-lg font-medium mb-4">
              {isEditing ? 'Edit List' : 'Create New List'}
            </h3>
            <p className="text-gray-600 mb-4">
              List form would go here. This is a placeholder modal.
            </p>
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => setIsModalOpen(false)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={() => setIsModalOpen(false)}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
              >
                {isEditing ? 'Update' : 'Create'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default ListsPage