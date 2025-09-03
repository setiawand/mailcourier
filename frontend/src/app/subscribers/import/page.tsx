import Link from 'next/link'
import { 
  ArrowLeftIcon,
  ArrowUpTrayIcon,
  DocumentTextIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  InformationCircleIcon,
  CloudArrowUpIcon
} from '@heroicons/react/24/outline'

export default function ImportSubscribersPage() {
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
              <h1 className="text-3xl font-bold text-gray-900">Import Subscribers</h1>
              <p className="text-gray-600 mt-1">Bulk import subscribers from CSV file</p>
            </div>
          </div>
        </div>

        {/* Import Instructions */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8">
          <div className="flex items-start">
            <InformationCircleIcon className="h-6 w-6 text-blue-600 mt-0.5 mr-3 flex-shrink-0" />
            <div>
              <h3 className="text-lg font-medium text-blue-900 mb-2">Import Instructions</h3>
              <ul className="text-sm text-blue-800 space-y-1">
                <li>• CSV file should have headers: email, name, status, lists, attributes</li>
                <li>• Email field is required for each subscriber</li>
                <li>• Status can be: confirmed, unconfirmed, unsubscribed</li>
                <li>• Lists should be comma-separated list names</li>
                <li>• Attributes should be valid JSON format</li>
                <li>• Maximum file size: 10MB</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Upload Form */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6">
            <form className="space-y-6">
              {/* File Upload */}
              <div className="border-b border-gray-200 pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
                  <CloudArrowUpIcon className="h-5 w-5 mr-2 text-indigo-600" />
                  Upload CSV File
                </h3>
                
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-indigo-400 transition-colors">
                  <ArrowUpTrayIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <div className="space-y-2">
                    <p className="text-lg font-medium text-gray-900">Drop your CSV file here</p>
                    <p className="text-gray-600">or</p>
                    <button
                      type="button"
                      className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg font-medium transition-colors"
                    >
                      Browse Files
                    </button>
                  </div>
                  <p className="text-sm text-gray-500 mt-4">Supported format: CSV (max 10MB)</p>
                </div>
              </div>

              {/* Import Options */}
              <div className="border-b border-gray-200 pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">Import Options</h3>
                
                <div className="space-y-4">
                  <div className="flex items-center">
                    <input
                      id="overwrite"
                      name="overwrite"
                      type="checkbox"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="overwrite" className="ml-3 block text-sm font-medium text-gray-700">
                      Overwrite existing subscribers with same email
                    </label>
                  </div>
                  
                  <div className="flex items-center">
                    <input
                      id="skipConfirmation"
                      name="skipConfirmation"
                      type="checkbox"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="skipConfirmation" className="ml-3 block text-sm font-medium text-gray-700">
                      Skip email confirmation for new subscribers
                    </label>
                  </div>
                  
                  <div className="flex items-center">
                    <input
                      id="subscribeToLists"
                      name="subscribeToLists"
                      type="checkbox"
                      defaultChecked
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="subscribeToLists" className="ml-3 block text-sm font-medium text-gray-700">
                      Subscribe to lists specified in CSV
                    </label>
                  </div>
                </div>
              </div>

              {/* Default Lists */}
              <div className="border-b border-gray-200 pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">Default Mailing Lists</h3>
                <p className="text-sm text-gray-600 mb-4">
                  Subscribe all imported subscribers to these lists (in addition to lists specified in CSV)
                </p>
                
                <div className="space-y-3">
                  <div className="flex items-center">
                    <input
                      id="default-newsletter"
                      name="defaultLists"
                      type="checkbox"
                      value="newsletter"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="default-newsletter" className="ml-3 block text-sm font-medium text-gray-700">
                      Newsletter
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      id="default-updates"
                      name="defaultLists"
                      type="checkbox"
                      value="updates"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="default-updates" className="ml-3 block text-sm font-medium text-gray-700">
                      Product Updates
                    </label>
                  </div>
                  <div className="flex items-center">
                    <input
                      id="default-promotions"
                      name="defaultLists"
                      type="checkbox"
                      value="promotions"
                      className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                    />
                    <label htmlFor="default-promotions" className="ml-3 block text-sm font-medium text-gray-700">
                      Promotions
                    </label>
                  </div>
                </div>
              </div>

              {/* CSV Template */}
              <div className="pb-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">CSV Template</h3>
                <p className="text-sm text-gray-600 mb-4">
                  Download a sample CSV template to ensure proper formatting
                </p>
                
                <button
                  type="button"
                  className="bg-gray-100 hover:bg-gray-200 text-gray-700 px-4 py-2 rounded-lg font-medium transition-colors flex items-center"
                >
                  <DocumentTextIcon className="h-5 w-5 mr-2" />
                  Download CSV Template
                </button>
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
                  className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors flex items-center"
                >
                  <ArrowUpTrayIcon className="h-5 w-5 mr-2" />
                  Start Import
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Import Status (Hidden by default, shown during import) */}
        <div className="mt-8 bg-white rounded-lg shadow-md p-6 hidden">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Import Progress</h3>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-gray-700">Processing subscribers...</span>
              <span className="text-sm text-gray-600">150 / 500</span>
            </div>
            
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div className="bg-indigo-600 h-2 rounded-full" style={{width: '30%'}}></div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <CheckCircleIcon className="h-6 w-6 text-green-600" />
                </div>
                <p className="text-2xl font-bold text-green-600">120</p>
                <p className="text-sm text-gray-600">Imported</p>
              </div>
              
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <ExclamationTriangleIcon className="h-6 w-6 text-yellow-600" />
                </div>
                <p className="text-2xl font-bold text-yellow-600">15</p>
                <p className="text-sm text-gray-600">Skipped</p>
              </div>
              
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
                </div>
                <p className="text-2xl font-bold text-red-600">5</p>
                <p className="text-sm text-gray-600">Errors</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}