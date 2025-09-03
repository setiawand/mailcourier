'use client'

import React, { useState } from 'react'
import { DocumentDuplicateIcon, CheckIcon } from '@heroicons/react/24/outline'

interface CopyTextProps {
  text: string
  hideText?: boolean
  className?: string
  iconSize?: 'sm' | 'md' | 'lg'
  showToast?: boolean
}

const CopyText: React.FC<CopyTextProps> = ({
  text,
  hideText = false,
  className = '',
  iconSize = 'sm',
  showToast = true
}) => {
  const [copied, setCopied] = useState(false)

  const handleCopy = async (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()

    try {
      // Use modern Clipboard API if available
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text)
      } else {
        // Fallback for older browsers or non-secure contexts
        const textArea = document.createElement('textarea')
        textArea.value = text
        textArea.style.position = 'fixed'
        textArea.style.left = '-999999px'
        textArea.style.top = '-999999px'
        document.body.appendChild(textArea)
        textArea.focus()
        textArea.select()
        document.execCommand('copy')
        document.body.removeChild(textArea)
      }

      setCopied(true)
      
      if (showToast) {
        // You can replace this with your toast notification system
        console.log('Text copied to clipboard!')
      }

      // Reset copied state after 2 seconds
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy text: ', err)
    }
  }

  const getIconSize = () => {
    switch (iconSize) {
      case 'sm':
        return 'h-4 w-4'
      case 'md':
        return 'h-5 w-5'
      case 'lg':
        return 'h-6 w-6'
      default:
        return 'h-4 w-4'
    }
  }

  return (
    <button
      type="button"
      onClick={handleCopy}
      className={`inline-flex items-center gap-2 text-gray-600 hover:text-gray-900 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-1 rounded ${className}`}
      title="Copy to clipboard"
    >
      {!hideText && (
        <span className="text-sm font-mono">{text}</span>
      )}
      {copied ? (
        <CheckIcon className={`${getIconSize()} text-green-600`} />
      ) : (
        <DocumentDuplicateIcon className={getIconSize()} />
      )}
    </button>
  )
}

export default CopyText