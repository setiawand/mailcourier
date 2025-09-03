import Link from 'next/link'
import { 
  ArrowLeftIcon,
  EnvelopeIcon,
  DocumentTextIcon,
  CalendarIcon,
  UserGroupIcon,
  EyeIcon,
  PaperAirplaneIcon
} from '@heroicons/react/24/outline'

export default function NewCampaignPage() {
  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <Link 
              href="/campaigns"
              className="mr-4 p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ArrowLeftIcon className="h-5 w-5" />
            </Link>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Create New Campaign</h1>
              <p className="text-gray-600 mt-1">Design and send your email campaign</p>
            </div>
          </div>
        </div>

        {/* Form */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6">
            <form className="space-y-8">
              {/* Basic Information */}
              <div className="border-b border-gray-200 pb-8">
                <h3 className="text-lg font-medium text-gray-900 mb-6 flex items-center">
                  <DocumentTextIcon className="h-5 w-5 mr-2 text-indigo-600" />
                  Campaign Details
                </h3>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="md:col-span-2">
                    <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
                      Campaign Name *
                    </label>
                    <input
                      type="text"
                      id="name"
                      name="name"
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="e.g., Monthly Newsletter - January 2024"
                    />
                  </div>
                  
                  <div className="md:col-span-2">
                    <label htmlFor="subject" className="block text-sm font-medium text-gray-700 mb-2">
                      Email Subject *
                    </label>
                    <input
                      type="text"
                      id="subject"
                      name="subject"
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="e.g., Your January Newsletter is Here!"
                    />
                  </div>
                  
                  <div>
                    <label htmlFor="fromName" className="block text-sm font-medium text-gray-700 mb-2">
                      From Name *
                    </label>
                    <input
                      type="text"
                      id="fromName"
                      name="fromName"
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="Your Company Name"
                    />
                  </div>
                  
                  <div>
                    <label htmlFor="fromEmail" className="block text-sm font-medium text-gray-700 mb-2">
                      From Email *
                    </label>
                    <div className="relative">
                      <EnvelopeIcon className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
                      <input
                        type="email"
                        id="fromEmail"
                        name="fromEmail"
                        required
                        className="pl-10 w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                        placeholder="noreply@yourcompany.com"
                      />
                    </div>
                  </div>
                </div>
              </div>

              {/* Recipients */}
              <div className="border-b border-gray-200 pb-8">
                <h3 className="text-lg font-medium text-gray-900 mb-6 flex items-center">
                  <UserGroupIcon className="h-5 w-5 mr-2 text-purple-600" />
                  Recipients
                </h3>
                
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-3">
                      Select Mailing Lists *
                    </label>
                    <div className="space-y-3">
                      <div className="flex items-center">
                        <input
                          id="list-newsletter"
                          name="lists"
                          type="checkbox"
                          value="newsletter"
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                        />
                        <label htmlFor="list-newsletter" className="ml-3 block text-sm text-gray-700">
                          <span className="font-medium">Newsletter</span>
                          <span className="text-gray-500 ml-2">(1,234 subscribers)</span>
                        </label>
                      </div>
                      <div className="flex items-center">
                        <input
                          id="list-updates"
                          name="lists"
                          type="checkbox"
                          value="updates"
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                        />
                        <label htmlFor="list-updates" className="ml-3 block text-sm text-gray-700">
                          <span className="font-medium">Product Updates</span>
                          <span className="text-gray-500 ml-2">(856 subscribers)</span>
                        </label>
                      </div>
                      <div className="flex items-center">
                        <input
                          id="list-promotions"
                          name="lists"
                          type="checkbox"
                          value="promotions"
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                        />
                        <label htmlFor="list-promotions" className="ml-3 block text-sm text-gray-700">
                          <span className="font-medium">Promotions</span>
                          <span className="text-gray-500 ml-2">(2,103 subscribers)</span>
                        </label>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Content */}
              <div className="border-b border-gray-200 pb-8">
                <h3 className="text-lg font-medium text-gray-900 mb-6 flex items-center">
                  <DocumentTextIcon className="h-5 w-5 mr-2 text-green-600" />
                  Email Content
                </h3>
                
                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-3">
                      Content Format
                    </label>
                    <div className="flex space-x-4">
                      <div className="flex items-center">
                        <input
                          id="format-html"
                          name="format"
                          type="radio"
                          value="html"
                          defaultChecked
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                        />
                        <label htmlFor="format-html" className="ml-3 block text-sm font-medium text-gray-700">
                          Rich HTML
                        </label>
                      </div>
                      <div className="flex items-center">
                        <input
                          id="format-markdown"
                          name="format"
                          type="radio"
                          value="markdown"
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                        />
                        <label htmlFor="format-markdown" className="ml-3 block text-sm font-medium text-gray-700">
                          Markdown
                        </label>
                      </div>
                      <div className="flex items-center">
                        <input
                          id="format-plain"
                          name="format"
                          type="radio"
                          value="plain"
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                        />
                        <label htmlFor="format-plain" className="ml-3 block text-sm font-medium text-gray-700">
                          Plain Text
                        </label>
                      </div>
                    </div>
                  </div>
                  
                  <div>
                    <label htmlFor="template" className="block text-sm font-medium text-gray-700 mb-2">
                      Email Template
                    </label>
                    <select
                      id="template"
                      name="template"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                    >
                      <option value="">Select a template</option>
                      <option value="default">Default Template</option>
                      <option value="newsletter">Newsletter Template</option>
                      <option value="promotional">Promotional Template</option>
                      <option value="announcement">Announcement Template</option>
                    </select>
                  </div>
                  
                  <div>
                    <label htmlFor="content" className="block text-sm font-medium text-gray-700 mb-2">
                      Email Content *
                    </label>
                    <textarea
                      id="content"
                      name="content"
                      rows={12}
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                      placeholder="Write your email content here..."
                    />
                  </div>
                </div>
              </div>

              {/* Scheduling */}
              <div className="pb-8">
                <h3 className="text-lg font-medium text-gray-900 mb-6 flex items-center">
                  <CalendarIcon className="h-5 w-5 mr-2 text-blue-600" />
                  Scheduling
                </h3>
                
                <div className="space-y-4">
                  <div className="flex items-center space-x-4">
                    <div className="flex items-center">
                      <input
                        id="send-now"
                        name="sendType"
                        type="radio"
                        value="now"
                        defaultChecked
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                      />
                      <label htmlFor="send-now" className="ml-3 block text-sm font-medium text-gray-700">
                        Send immediately
                      </label>
                    </div>
                    <div className="flex items-center">
                      <input
                        id="send-later"
                        name="sendType"
                        type="radio"
                        value="scheduled"
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                      />
                      <label htmlFor="send-later" className="ml-3 block text-sm font-medium text-gray-700">
                        Schedule for later
                      </label>
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label htmlFor="sendDate" className="block text-sm font-medium text-gray-700 mb-2">
                        Send Date
                      </label>
                      <input
                        type="date"
                        id="sendDate"
                        name="sendDate"
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                      />
                    </div>
                    <div>
                      <label htmlFor="sendTime" className="block text-sm font-medium text-gray-700 mb-2">
                        Send Time
                      </label>
                      <input
                        type="time"
                        id="sendTime"
                        name="sendTime"
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                      />
                    </div>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex justify-between pt-6 border-t border-gray-200">
                <div className="flex space-x-3">
                  <button
                    type="button"
                    className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors flex items-center"
                  >
                    <EyeIcon className="h-5 w-5 mr-2" />
                    Preview
                  </button>
                  <button
                    type="button"
                    className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
                  >
                    Save as Draft
                  </button>
                </div>
                
                <div className="flex space-x-3">
                  <Link
                    href="/campaigns"
                    className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
                  >
                    Cancel
                  </Link>
                  <button
                    type="submit"
                    className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium transition-colors flex items-center"
                  >
                    <PaperAirplaneIcon className="h-5 w-5 mr-2" />
                    Create Campaign
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}