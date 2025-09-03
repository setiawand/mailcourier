'use client'

import React from 'react'
import { PlusIcon } from '@heroicons/react/24/outline'

interface EmptyPlaceholderProps {
  icon?: React.ComponentType<{ className?: string }>
  label?: string
  description?: string
  className?: string
  children?: React.ReactNode
}

const EmptyPlaceholder: React.FC<EmptyPlaceholderProps> = ({
  icon: Icon = PlusIcon,
  label = 'No data available',
  description,
  className = '',
  children
}) => {
  return (
    <div className={`flex flex-col items-center justify-center py-12 px-4 ${className}`}>
      <div className="text-gray-400 mb-4">
        <Icon className="h-16 w-16" />
      </div>
      
      <h3 className="text-lg font-medium text-gray-900 mb-2">
        {label}
      </h3>
      
      {description && (
        <p className="text-gray-500 text-center max-w-md mb-6">
          {description}
        </p>
      )}
      
      {children && (
        <div className="mt-4">
          {children}
        </div>
      )}
    </div>
  )
}

export default EmptyPlaceholder