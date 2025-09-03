import Link from 'next/link'
import { 
  EnvelopeIcon, 
  Cog6ToothIcon,
  UserIcon,
  ServerIcon,
  ShieldCheckIcon,
  BellIcon,
  PaintBrushIcon,
  DocumentTextIcon
} from '@heroicons/react/24/outline'

export default function SettingsPage() {
  const settingsCategories = [
    {
      id: 'general',
      name: 'General Settings',
      description: 'Basic application configuration',
      icon: Cog6ToothIcon,
      settings: [
        { name: 'Application Name', value: 'MailCourier', type: 'text' },
        { name: 'Default Language', value: 'English', type: 'select' },
        { name: 'Timezone', value: 'UTC', type: 'select' },
        { name: 'Date Format', value: 'MM/DD/YYYY', type: 'select' }
      ]
    },
    {
      id: 'smtp',
      name: 'SMTP Settings',
      description: 'Email server configuration',
      icon: ServerIcon,
      settings: [
        { name: 'SMTP Host', value: 'smtp.mailcourier.com', type: 'text' },
        { name: 'SMTP Port', value: '587', type: 'number' },
        { name: 'Username', value: 'admin@mailcourier.com', type: 'email' },
        { name: 'Use TLS', value: true, type: 'boolean' }
      ]
    },
    {
      id: 'security',
      name: 'Security',
      description: 'Authentication and security settings',
      icon: ShieldCheckIcon,
      settings: [
        { name: 'Two-Factor Authentication', value: false, type: 'boolean' },
        { name: 'Session Timeout (minutes)', value: '30', type: 'number' },
        { name: 'Password Minimum Length', value: '8', type: 'number' },
        { name: 'Require Password Change', value: false, type: 'boolean' }
      ]
    },
    {
      id: 'notifications',
      name: 'Notifications',
      description: 'Email and system notifications',
      icon: BellIcon,
      settings: [
        { name: 'Campaign Completion Alerts', value: true, type: 'boolean' },
        { name: 'Bounce Notifications', value: true, type: 'boolean' },
        { name: 'Daily Reports', value: false, type: 'boolean' },
        { name: 'System Maintenance Alerts', value: true, type: 'boolean' }
      ]
    }
  ]

  const renderSettingInput = (setting: any) => {
    switch (setting.type) {
      case 'boolean':
        return (
          <label className="relative inline-flex items-center cursor-pointer">
            <input
              type="checkbox"
              className="sr-only peer"
              defaultChecked={setting.value}
            />
            <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-indigo-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-indigo-600"></div>
          </label>
        )
      case 'select':
        return (
          <select className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm">
            <option>{setting.value}</option>
          </select>
        )
      case 'number':
        return (
          <input
            type="number"
            defaultValue={setting.value}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
          />
        )
      default:
        return (
          <input
            type={setting.type}
            defaultValue={setting.value}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
          />
        )
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <Link href="/" className="flex items-center mr-8">
                <EnvelopeIcon className="h-8 w-8 text-indigo-600 mr-3" />
                <h1 className="text-2xl font-bold text-gray-900">MailCourier</h1>
              </Link>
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
              <Link href="/settings" className="text-indigo-600 font-medium border-b-2 border-indigo-600 pb-1">
                Settings
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Header */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900">Settings</h2>
          <p className="text-gray-600 mt-2">Manage your application configuration and preferences</p>
        </div>

        {/* Settings Categories */}
        <div className="space-y-8">
          {settingsCategories.map((category) => {
            const IconComponent = category.icon
            return (
              <div key={category.id} className="bg-white rounded-lg shadow-md overflow-hidden">
                <div className="px-6 py-4 border-b border-gray-200">
                  <div className="flex items-center">
                    <IconComponent className="h-6 w-6 text-indigo-600 mr-3" />
                    <div>
                      <h3 className="text-lg font-medium text-gray-900">{category.name}</h3>
                      <p className="text-sm text-gray-500">{category.description}</p>
                    </div>
                  </div>
                </div>
                <div className="px-6 py-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {category.settings.map((setting, index) => (
                      <div key={index} className="space-y-2">
                        <label className="block text-sm font-medium text-gray-700">
                          {setting.name}
                        </label>
                        {renderSettingInput(setting)}
                      </div>
                    ))}
                  </div>
                  <div className="mt-6 flex justify-end">
                    <button className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg font-medium transition-colors">
                      Save Changes
                    </button>
                  </div>
                </div>
              </div>
            )
          })}
        </div>

        {/* Additional Settings */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center mb-4">
              <UserIcon className="h-6 w-6 text-indigo-600 mr-3" />
              <h3 className="text-lg font-medium text-gray-900">User Management</h3>
            </div>
            <p className="text-sm text-gray-600 mb-4">
              Manage user accounts, roles, and permissions
            </p>
            <button className="bg-gray-100 hover:bg-gray-200 text-gray-800 px-4 py-2 rounded-lg font-medium transition-colors">
              Manage Users
            </button>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center mb-4">
              <DocumentTextIcon className="h-6 w-6 text-indigo-600 mr-3" />
              <h3 className="text-lg font-medium text-gray-900">Email Templates</h3>
            </div>
            <p className="text-sm text-gray-600 mb-4">
              Create and manage email templates for your campaigns
            </p>
            <button className="bg-gray-100 hover:bg-gray-200 text-gray-800 px-4 py-2 rounded-lg font-medium transition-colors">
              Manage Templates
            </button>
          </div>
        </div>

        {/* System Information */}
        <div className="mt-8 bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center mb-4">
            <Cog6ToothIcon className="h-6 w-6 text-indigo-600 mr-3" />
            <h3 className="text-lg font-medium text-gray-900">System Information</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <p className="text-sm text-gray-600">Version</p>
              <p className="text-sm font-medium text-gray-900">MailCourier v1.0.0</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Database</p>
              <p className="text-sm font-medium text-gray-900">PostgreSQL 14.0</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Last Backup</p>
              <p className="text-sm font-medium text-gray-900">2024-01-20 03:00 UTC</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}