'use client'

import React, { useState, useEffect } from 'react'
import RichtextEditor from './RichtextEditor'
import { 
  CodeBracketIcon, 
  DocumentTextIcon,
  EyeIcon,
  PhotoIcon,
  PencilSquareIcon
} from '@heroicons/react/24/outline'

type ContentType = 'richtext' | 'html' | 'markdown' | 'plain'
type EditorType = 'richtext' | 'visual' | 'html' | 'markdown' | 'plain'

interface Template {
  id: number
  name: string
  type: string
  subject: string
  body: string
}

interface EditorProps {
  value: string
  onChange: (value: string) => void
  contentType?: ContentType
  onContentTypeChange?: (type: ContentType) => void
  templates?: Template[]
  selectedTemplate?: Template | null
  onTemplateChange?: (template: Template | null) => void
  disabled?: boolean
  showPreview?: boolean
  onPreview?: () => void
}

const Editor: React.FC<EditorProps> = ({
  value,
  onChange,
  contentType = 'richtext',
  onContentTypeChange,
  templates = [],
  selectedTemplate,
  onTemplateChange,
  disabled = false,
  showPreview = true,
  onPreview
}) => {
  const [editorType, setEditorType] = useState<EditorType>(contentType)
  const [isPreviewVisible, setIsPreviewVisible] = useState(false)

  useEffect(() => {
    setEditorType(contentType)
  }, [contentType])

  const handleContentTypeChange = (type: ContentType) => {
    setEditorType(type)
    onContentTypeChange?.(type)
  }

  const handleTemplateSelect = (templateId: string) => {
    if (templateId === '') {
      onTemplateChange?.(null)
      return
    }
    
    const template = templates.find(t => t.id.toString() === templateId)
    if (template) {
      onTemplateChange?.(template)
      onChange(template.body)
    }
  }

  const renderEditor = () => {
    switch (editorType) {
      case 'richtext':
        return (
          <RichtextEditor
            value={value}
            onChange={onChange}
            disabled={disabled}
            height={500}
          />
        )
      
      case 'html':
        return (
          <div className="border border-gray-300 rounded-lg">
            <div className="bg-gray-50 px-4 py-2 border-b border-gray-300 flex items-center">
              <CodeBracketIcon className="h-5 w-5 text-gray-600 mr-2" />
              <span className="text-sm font-medium text-gray-700">HTML Editor</span>
            </div>
            <textarea
              value={value}
              onChange={(e) => onChange(e.target.value)}
              disabled={disabled}
              className="w-full h-96 p-4 font-mono text-sm border-0 focus:ring-2 focus:ring-blue-500 resize-none rounded-b-lg"
              placeholder="Enter HTML content..."
            />
          </div>
        )
      
      case 'markdown':
        return (
          <div className="border border-gray-300 rounded-lg">
            <div className="bg-gray-50 px-4 py-2 border-b border-gray-300 flex items-center">
              <DocumentTextIcon className="h-5 w-5 text-gray-600 mr-2" />
              <span className="text-sm font-medium text-gray-700">Markdown Editor</span>
            </div>
            <textarea
              value={value}
              onChange={(e) => onChange(e.target.value)}
              disabled={disabled}
              className="w-full h-96 p-4 font-mono text-sm border-0 focus:ring-2 focus:ring-blue-500 resize-none rounded-b-lg"
              placeholder="Enter Markdown content...\n\n# Heading 1\n## Heading 2\n\n**Bold text**\n*Italic text*\n\n- List item 1\n- List item 2\n\n[Link text](https://example.com)"
            />
          </div>
        )
      
      case 'plain':
        return (
          <div className="border border-gray-300 rounded-lg">
            <div className="bg-gray-50 px-4 py-2 border-b border-gray-300 flex items-center">
              <PencilSquareIcon className="h-5 w-5 text-gray-600 mr-2" />
              <span className="text-sm font-medium text-gray-700">Plain Text Editor</span>
            </div>
            <textarea
              value={value}
              onChange={(e) => onChange(e.target.value)}
              disabled={disabled}
              className="w-full h-96 p-4 text-sm border-0 focus:ring-2 focus:ring-blue-500 resize-none rounded-b-lg"
              placeholder="Enter plain text content..."
            />
          </div>
        )
      
      default:
        return (
          <RichtextEditor
            value={value}
            onChange={onChange}
            disabled={disabled}
            height={500}
          />
        )
    }
  }

  return (
    <div className="editor-container">
      {/* Editor Controls */}
      <div className="mb-4 flex flex-wrap items-center gap-4">
        {/* Content Type Selector */}
        <div className="flex items-center space-x-2">
          <label className="text-sm font-medium text-gray-700">Content Type:</label>
          <select
            value={editorType}
            onChange={(e) => handleContentTypeChange(e.target.value as ContentType)}
            disabled={disabled}
            className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="richtext">Rich Text</option>
            <option value="html">HTML</option>
            <option value="markdown">Markdown</option>
            <option value="plain">Plain Text</option>
          </select>
        </div>

        {/* Template Selector */}
        {templates.length > 0 && (
          <div className="flex items-center space-x-2">
            <label className="text-sm font-medium text-gray-700">Template:</label>
            <select
              value={selectedTemplate?.id.toString() || ''}
              onChange={(e) => handleTemplateSelect(e.target.value)}
              disabled={disabled}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Select a template...</option>
              {templates.map((template) => (
                <option key={template.id} value={template.id.toString()}>
                  {template.name}
                </option>
              ))}
            </select>
          </div>
        )}

        {/* Preview Button */}
        {showPreview && (
          <button
            onClick={() => {
              setIsPreviewVisible(true)
              onPreview?.()
            }}
            disabled={disabled}
            className="flex items-center space-x-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <EyeIcon className="h-4 w-4" />
            <span>Preview</span>
          </button>
        )}
      </div>

      {/* Editor */}
      <div className="editor-wrapper">
        {renderEditor()}
      </div>

      {/* Preview Modal */}
      {isPreviewVisible && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between p-6 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Content Preview</h3>
              <button
                onClick={() => setIsPreviewVisible(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            
            <div className="flex-1 p-6 overflow-auto">
              <div className="prose max-w-none">
                {editorType === 'html' ? (
                  <div dangerouslySetInnerHTML={{ __html: value }} />
                ) : editorType === 'markdown' ? (
                  <div className="whitespace-pre-wrap font-mono text-sm">
                    {value}
                  </div>
                ) : editorType === 'plain' ? (
                  <div className="whitespace-pre-wrap">
                    {value}
                  </div>
                ) : (
                  <div dangerouslySetInnerHTML={{ __html: value }} />
                )}
              </div>
            </div>
            
            <div className="flex justify-end p-6 border-t border-gray-200">
              <button
                onClick={() => setIsPreviewVisible(false)}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
              >
                Close Preview
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Editor