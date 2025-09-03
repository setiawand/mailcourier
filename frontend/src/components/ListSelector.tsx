'use client'

import React, { useState, useEffect, useMemo } from 'react'
import { XMarkIcon, ChevronDownIcon } from '@heroicons/react/24/outline'

interface List {
  id: number
  name: string
  subscriptionStatus?: string
  optin?: 'single' | 'double'
}

interface ListSelectorProps {
  label?: string
  placeholder?: string
  message?: string
  required?: boolean
  disabled?: boolean
  className?: string
  selected: List[]
  all: List[]
  onChange: (selected: List[]) => void
}

const ListSelector: React.FC<ListSelectorProps> = ({
  label = '',
  placeholder = 'Search lists...',
  message = '',
  required = false,
  disabled = false,
  className = '',
  selected,
  all,
  onChange
}) => {
  const [query, setQuery] = useState('')
  const [selectedItems, setSelectedItems] = useState<List[]>(selected)
  const [isOpen, setIsOpen] = useState(false)

  // Update selectedItems when selected prop changes
  useEffect(() => {
    setSelectedItems([...selected])
  }, [selected])

  // Filter available lists based on query and selected items
  const filteredLists = useMemo(() => {
    const selectedIds = new Set(selectedItems.map(item => item.id))
    const queryLower = query.toLowerCase()
    
    return all.filter(list => 
      !selectedIds.has(list.id) && 
      list.name.toLowerCase().includes(queryLower)
    )
  }, [all, selectedItems, query])

  const selectList = (list: List) => {
    const newSelected = [...selectedItems, list]
    setSelectedItems(newSelected)
    onChange(newSelected)
    setQuery('')
    setIsOpen(false)
  }

  const removeList = (id: number) => {
    const newSelected = selectedItems.filter(item => item.id !== id)
    setSelectedItems(newSelected)
    onChange(newSelected)
  }

  const getStatusColor = (status?: string) => {
    switch (status) {
      case 'confirmed':
        return 'bg-green-100 text-green-800'
      case 'unconfirmed':
        return 'bg-yellow-100 text-yellow-800'
      case 'unsubscribed':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className={`list-selector ${className}`}>
      {/* Selected Lists Tags */}
      {selectedItems.length > 0 && (
        <div className="mb-3">
          <div className="flex flex-wrap gap-2">
            {selectedItems.map(list => (
              <span
                key={list.id}
                className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                  getStatusColor(list.subscriptionStatus)
                }`}
              >
                {list.name}
                {list.optin === 'double' && list.subscriptionStatus && (
                  <sup className="ml-1 text-xs">
                    {list.subscriptionStatus}
                  </sup>
                )}
                {!disabled && (
                  <button
                    type="button"
                    onClick={() => removeList(list.id)}
                    className="ml-2 inline-flex items-center justify-center w-4 h-4 text-current hover:bg-black hover:bg-opacity-10 rounded-full"
                  >
                    <XMarkIcon className="w-3 h-3" />
                  </button>
                )}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Input Field */}
      <div className="relative">
        <label className="block text-sm font-medium text-gray-700 mb-1">
          {label} {selectedItems.length > 0 && `(${selectedItems.length})`}
          {required && <span className="text-red-500 ml-1">*</span>}
        </label>
        
        <div className="relative">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onFocus={() => setIsOpen(true)}
            onBlur={() => setTimeout(() => setIsOpen(false), 200)}
            placeholder={placeholder}
            disabled={disabled || all.length === 0}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
          <ChevronDownIcon className="absolute right-3 top-2.5 h-5 w-5 text-gray-400 pointer-events-none" />
        </div>

        {/* Dropdown */}
        {isOpen && filteredLists.length > 0 && (
          <div className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg max-h-60 overflow-auto">
            {filteredLists.map(list => (
              <button
                key={list.id}
                type="button"
                onClick={() => selectList(list)}
                className="w-full px-3 py-2 text-left hover:bg-gray-50 focus:bg-gray-50 focus:outline-none first:rounded-t-lg last:rounded-b-lg"
              >
                <div className="flex items-center justify-between">
                  <span className="text-gray-900">{list.name}</span>
                  {list.optin === 'double' && (
                    <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
                      Double opt-in
                    </span>
                  )}
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Message */}
      {message && (
        <p className="mt-1 text-sm text-gray-600">{message}</p>
      )}
    </div>
  )
}

export default ListSelector