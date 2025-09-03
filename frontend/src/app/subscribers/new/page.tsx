import Link from 'next/link'
import { 
  ArrowLeftIcon,
  UserPlusIcon,
  EnvelopeIcon,
  UserIcon,
  TagIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline'

export default function NewSubscriberPage() {
  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <Link 
              href="/subscribers"
              className="mr-4 p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ArrowLeftIcon className="h-5 w-5" />
            </Link>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Add New Subscriber</h1>
              <p className="text-gray-600 mt-1">Create a new subscriber and manage their subscriptions</p>
            </div>
          </div>
        </div>

        {/* Form */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6">
            <form className="space-y-6">
              {/* Basic Information */}
              <div className="border-b border-gray-200 pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
                  <UserIcon className="h-5 w-5 mr-2 text-indigo-600" />
                  Basic Information
                </h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
                      Email Address *
                    </label>
                    <div className="relative">
                      <EnvelopeIcon className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
                      <input
                        type="email"
                        id="email"
                        name="email"
                        required
                        className="pl-10 w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                        placeholder="subscriber@example.com"
                      />
                    </div>
                  </div>
                  
                  <div>
                    <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
                      Full Name
                    </label>
                    <div className="relative">
                      <UserIcon className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
                      <input
                        type="text"
                        id="name"
                        name="name"
                        className="pl-10 w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                        placeholder="John Doe"
                      />
                    </div>
                  </div>
                </div>
              </div>

              {/* Status */}
              <div className="border-b border-gray-200 pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
                  <CheckCircleIcon className="h-5 w-5 mr-2 text-green-600" />
                  Subscription Status
                </h3>
                
                <div className="space-y-3">
                  <div className="flex items-center">
                    <input
                      id="confirmed"
                      name="status"
                      type="radio"
                      value="confirmed"
                      defaultChecked
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                    />
                    <label htmlFor="confirmed" className="ml-3 block text-sm font-medium text-gray-700">
                      Confirmed - Subscriber has confirmed their email
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      id="unconfirmed"
                      name="status"
                      type="radio"
                      value="unconfirmed"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                    />
                    <label htmlFor="unconfirmed" className="ml-3 block text-sm font-medium text-gray-700">
                      Unconfirmed - Requires email confirmation
                    </label>
                  </div>
                </div>
                
                <div className="mt-4">
                  <div className="flex items-center">
                    <input
                      id="preconfirm"
                      name="preconfirm"
                      type="checkbox"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="preconfirm" className="ml-3 block text-sm font-medium text-gray-700">
                      Skip confirmation email and mark as confirmed
                    </label>
                  </div>
                </div>
              </div>

              {/* Mailing Lists */}
              <div className="border-b border-gray-200 pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
                  <TagIcon className="h-5 w-5 mr-2 text-purple-600" />
                  Mailing Lists
                </h3>
                
                <div className="space-y-3">
                  <div className="flex items-center">
                    <input
                      id="newsletter"
                      name="lists"
                      type="checkbox"
                      value="newsletter"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="newsletter" className="ml-3 block text-sm font-medium text-gray-700">
                      Newsletter - Weekly updates and news
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      id="updates"
                      name="lists"
                      type="checkbox"
                      value="updates"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="updates" className="ml-3 block text-sm font-medium text-gray-700">
                      Product Updates - Feature announcements
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      id="promotions"
                      name="lists"
                      type="checkbox"
                      value="promotions"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="promotions" className="ml-3 block text-sm font-medium text-gray-700">
                      Promotions - Special offers and discounts
                    </label>
                  </div>
                </div>
              </div>

              {/* Custom Attributes */}
              <div className="pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">
                  Custom Attributes (JSON)
                </h3>
                <p className="text-sm text-gray-600 mb-3">
                  Optional custom attributes in JSON format. Example: {'{"job": "developer", "location": "Jakarta"}'}
                </p>
                <textarea
                  id="attributes"
                  name="attributes"
                  rows={4}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                  placeholder='{"job": "developer", "location": "Jakarta", "interests": ["tech", "startup"]}'
                />
              </div>

              {/* Action Buttons */}
              <div className="flex justify-end space-x-3 pt-6 border-t border-gray-200">
                <Link
                  href="/subscribers"
                  className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
                >
                  Cancel
                </Link>
                <button
                  type="submit"
                  className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium transition-colors flex items-center"
                >
                  <UserPlusIcon className="h-5 w-5 mr-2" />
                  Add Subscriber
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}