'use client'

import React, { useState, useEffect, useRef } from 'react'
import { Editor } from '@tinymce/tinymce-react'
import { 
  CodeBracketIcon, 
  PhotoIcon, 
  DocumentTextIcon,
  XMarkIcon
} from '@heroicons/react/24/outline'

interface RichtextEditorProps {
  value: string
  onChange: (value: string) => void
  disabled?: boolean
  height?: number
  placeholder?: string
}

const RichtextEditor: React.FC<RichtextEditorProps> = ({
  value,
  onChange,
  disabled = false,
  height = 500,
  placeholder = 'Start writing your content...'
}) => {
  const [isReady, setIsReady] = useState(false)
  const [isSourceVisible, setIsSourceVisible] = useState(false)
  const [isInsertHTMLVisible, setIsInsertHTMLVisible] = useState(false)
  const [isMediaVisible, setIsMediaVisible] = useState(false)
  const [sourceBody, setSourceBody] = useState('')
  const [insertHTMLSnippet, setInsertHTMLSnippet] = useState('')
  const editorRef = useRef<any>(null)

  const editorConfig = {
    height,
    menubar: false,
    plugins: [
      'anchor', 'autolink', 'charmap', 'emoticons', 'fullscreen',
      'help', 'image', 'link', 'lists', 'paste', 'searchreplace',
      'table', 'visualblocks', 'visualchars', 'wordcount', 'code'
    ],
    toolbar: `undo redo | formatselect fontsizeselect |
              bold italic underline strikethrough forecolor backcolor |
              alignleft aligncenter alignright alignjustify |
              bullist numlist table image | outdent indent |
              link removeformat | code fullscreen help`,
    fontsize_formats: '10px 11px 12px 14px 15px 16px 18px 24px 36px',
    content_style: `
      body { 
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
        font-size: 15px; 
        line-height: 1.6;
        color: #374151;
      }
      img { max-width: 100%; height: auto; }
      a { color: #3b82f6; text-decoration: underline; }
      table, td { border-color: #d1d5db; }
      blockquote { 
        border-left: 4px solid #e5e7eb; 
        margin: 1em 0; 
        padding-left: 1em; 
        color: #6b7280;
      }
    `,
    setup: (editor: any) => {
      // Custom HTML source code button
      editor.ui.registry.addButton('html_source', {
        icon: 'sourcecode',
        tooltip: 'View HTML Source',
        onAction: () => {
          setSourceBody(editor.getContent())
          setIsSourceVisible(true)
        }
      })

      // Custom insert HTML button
      editor.ui.registry.addButton('insert_html', {
        icon: 'code-sample',
        tooltip: 'Insert HTML',
        onAction: () => {
          setInsertHTMLSnippet('')
          setIsInsertHTMLVisible(true)
        }
      })

      // Custom media button
      editor.ui.registry.addButton('media_picker', {
        icon: 'image',
        tooltip: 'Insert Media',
        onAction: () => {
          setIsMediaVisible(true)
        }
      })

      editor.on('init', () => {
        setIsReady(true)
        if (!disabled) {
          editor.focus()
        }
      })

      // Keyboard shortcuts
      editor.addShortcut('ctrl+s', 'Save content', () => {
        // Emit save event
        console.log('Save shortcut pressed')
      })

      editor.addShortcut('f9', 'Preview', () => {
        // Emit preview event
        console.log('Preview shortcut pressed')
      })
    },
    init_instance_callback: (editor: any) => {
      editorRef.current = editor
    }
  }

  const handleEditorChange = (content: string) => {
    onChange(content)
  }

  const handleSaveSource = () => {
    if (editorRef.current) {
      editorRef.current.setContent(sourceBody)
      onChange(sourceBody)
    }
    setIsSourceVisible(false)
  }

  const handleInsertHTML = () => {
    if (editorRef.current && insertHTMLSnippet.trim()) {
      editorRef.current.insertContent(insertHTMLSnippet)
      const newContent = editorRef.current.getContent()
      onChange(newContent)
    }
    setIsInsertHTMLVisible(false)
    setInsertHTMLSnippet('')
  }

  const formatHTML = (htmlContent: string) => {
    // Simple HTML formatting - you might want to use a proper HTML formatter
    return htmlContent
      .replace(/></g, '>\n<')
      .replace(/\n\s*\n/g, '\n')
      .trim()
  }

  const handleFormatSource = () => {
    setSourceBody(formatHTML(sourceBody))
  }

  const handleFormatSnippet = () => {
    setInsertHTMLSnippet(formatHTML(insertHTMLSnippet))
  }

  return (
    <div className="richtext-editor">
      <Editor
        apiKey="your-tinymce-api-key" // Replace with your TinyMCE API key or use self-hosted
        value={value}
        onEditorChange={handleEditorChange}
        init={editorConfig}
        disabled={disabled}
      />

      {/* HTML Source Modal */}
      {isSourceVisible && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between p-6 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">HTML Source</h3>
              <button
                onClick={() => setIsSourceVisible(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>
            
            <div className="flex-1 p-6 overflow-hidden">
              <textarea
                value={sourceBody}
                onChange={(e) => setSourceBody(e.target.value)}
                className="w-full h-96 p-4 border border-gray-300 rounded-lg font-mono text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none"
                placeholder="Enter HTML content..."
              />
            </div>
            
            <div className="flex justify-end space-x-3 p-6 border-t border-gray-200">
              <button
                onClick={handleFormatSource}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
              >
                Format HTML
              </button>
              <button
                onClick={() => setIsSourceVisible(false)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleSaveSource}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
              >
                Save
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Insert HTML Modal */}
      {isInsertHTMLVisible && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between p-6 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Insert HTML</h3>
              <button
                onClick={() => setIsInsertHTMLVisible(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>
            
            <div className="flex-1 p-6 overflow-hidden">
              <textarea
                value={insertHTMLSnippet}
                onChange={(e) => setInsertHTMLSnippet(e.target.value)}
                className="w-full h-64 p-4 border border-gray-300 rounded-lg font-mono text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none"
                placeholder="Enter HTML snippet to insert..."
              />
            </div>
            
            <div className="flex justify-end space-x-3 p-6 border-t border-gray-200">
              <button
                onClick={handleFormatSnippet}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
              >
                Format HTML
              </button>
              <button
                onClick={() => setIsInsertHTMLVisible(false)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleInsertHTML}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
                disabled={!insertHTMLSnippet.trim()}
              >
                Insert
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Media Picker Modal - Placeholder */}
      {isMediaVisible && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] flex flex-col">
            <div className="flex items-center justify-between p-6 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">Media Library</h3>
              <button
                onClick={() => setIsMediaVisible(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>
            
            <div className="flex-1 p-6 flex items-center justify-center">
              <div className="text-center">
                <PhotoIcon className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">Media library component would go here</p>
                <p className="text-sm text-gray-500 mt-2">This is a placeholder for the media picker functionality</p>
              </div>
            </div>
            
            <div className="flex justify-end space-x-3 p-6 border-t border-gray-200">
              <button
                onClick={() => setIsMediaVisible(false)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default RichtextEditor