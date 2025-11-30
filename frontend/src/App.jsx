// frontend/src/App.jsx
import { useState } from 'react'
import { Upload, Loader2, CheckCircle2, XCircle, Youtube } from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'

function App() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'general',
    platforms: 'youtube',
    language: 'id',
    tone: 'casual',
    youtube_privacy: 'public'
  })
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  // Dropzone config
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'video/*': ['.mp4', '.mov', '.avi', '.mkv']
    },
    maxFiles: 1,
    onDrop: (acceptedFiles) => {
      const videoFile = acceptedFiles[0]
      setFile(videoFile)
      setPreview(URL.createObjectURL(videoFile))
      setError(null)
      setResult(null)
    }
  })

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!file) {
      setError('Please select a video file')
      return
    }

    setUploading(true)
    setProgress(0)
    setError(null)
    setResult(null)

    const data = new FormData()
    data.append('file', file)
    data.append('title', formData.title || file.name)
    data.append('description', formData.description)
    data.append('category', formData.category)
    data.append('platforms', formData.platforms)
    data.append('language', formData.language)
    data.append('tone', formData.tone)
    data.append('youtube_privacy', formData.youtube_privacy)

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return prev
          }
          return prev + 10
        })
      }, 500)

      const response = await axios.post(
        'http://127.0.0.1:8000/api/v1/auto/upload-and-publish',
        data,
        {
          headers: {
            'Content-Type': 'multipart/form-data'
          },
          timeout: 300000 // 5 minutes
        }
      )

      clearInterval(progressInterval)
      setProgress(100)
      setResult(response.data)
      setUploading(false)

    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Upload failed')
      setUploading(false)
      setProgress(0)
    }
  }

  const reset = () => {
    setFile(null)
    setPreview(null)
    setResult(null)
    setError(null)
    setProgress(0)
    setFormData({
      title: '',
      description: '',
      category: 'general',
      platforms: 'youtube',
      language: 'id',
      tone: 'casual',
      youtube_privacy: 'public'
    })
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center gap-3">
            <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-2 rounded-lg">
              <Youtube className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                AI Video Auto Upload
              </h1>
              <p className="text-gray-600 text-sm">
                Upload video → AI generates content → Auto publish to YouTube
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid lg:grid-cols-2 gap-8">
          
          {/* Left Column - Upload Form */}
          <div className="space-y-6">
            
            {/* Dropzone */}
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
                <Upload className="w-5 h-5 text-blue-600" />
                Upload Video
              </h2>
              
              <div
                {...getRootProps()}
                className={`
                  border-2 border-dashed rounded-xl p-12 text-center cursor-pointer
                  transition-all duration-200
                  ${isDragActive 
                    ? 'border-blue-500 bg-blue-50' 
                    : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
                  }
                `}
              >
                <input {...getInputProps()} />
                <Upload className={`
                  w-16 h-16 mx-auto mb-4
                  ${isDragActive ? 'text-blue-500' : 'text-gray-400'}
                `} />
                {isDragActive ? (
                  <p className="text-blue-600 font-medium">Drop video here...</p>
                ) : (
                  <>
                    <p className="text-gray-600 font-medium mb-2">
                      Drag & drop video here, or click to select
                    </p>
                    <p className="text-sm text-gray-400">
                      Supports: MP4, MOV, AVI, MKV (max 500MB)
                    </p>
                  </>
                )}
              </div>

              {/* Video Preview */}
              {preview && (
                <div className="mt-4">
                  <video
                    src={preview}
                    controls
                    className="w-full rounded-lg border-2 border-gray-200"
                  />
                  <div className="mt-2 flex items-center justify-between text-sm">
                    <span className="text-gray-600">
                      {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                    </span>
                    <button
                      onClick={() => {
                        setFile(null)
                        setPreview(null)
                      }}
                      className="text-red-500 hover:text-red-600"
                    >
                      Remove
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* Form */}
            <form onSubmit={handleSubmit} className="bg-white rounded-2xl shadow-lg p-6 space-y-4">
              <h2 className="text-xl font-bold mb-4">Video Details</h2>
              
              {/* Title */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Title *
                </label>
                <input
                  type="text"
                  name="title"
                  value={formData.title}
                  onChange={handleInputChange}
                  placeholder="Enter video title..."
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  required
                />
              </div>

              {/* Description */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Description
                </label>
                <textarea
                  name="description"
                  value={formData.description}
                  onChange={handleInputChange}
                  placeholder="Optional description..."
                  rows={3}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              {/* Category */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Category
                </label>
                <select
                  name="category"
                  value={formData.category}
                  onChange={handleInputChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="general">General</option>
                  <option value="tutorial">Tutorial</option>
                  <option value="gaming">Gaming</option>
                  <option value="vlog">Vlog</option>
                  <option value="comedy">Comedy</option>
                  <option value="education">Education</option>
                </select>
              </div>

              {/* Settings Row */}
              <div className="grid grid-cols-2 gap-4">
                {/* Language */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Language
                  </label>
                  <select
                    name="language"
                    value={formData.language}
                    onChange={handleInputChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="id">Indonesian</option>
                    <option value="en">English</option>
                  </select>
                </div>

                {/* Tone */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Tone
                  </label>
                  <select
                    name="tone"
                    value={formData.tone}
                    onChange={handleInputChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="casual">Casual</option>
                    <option value="professional">Professional</option>
                    <option value="funny">Funny</option>
                    <option value="inspiring">Inspiring</option>
                  </select>
                </div>
              </div>

              {/* Privacy */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  YouTube Privacy
                </label>
                <select
                  name="youtube_privacy"
                  value={formData.youtube_privacy}
                  onChange={handleInputChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="public">Public</option>
                  <option value="unlisted">Unlisted</option>
                  <option value="private">Private</option>
                </select>
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={!file || uploading}
                className={`
                  w-full py-3 px-6 rounded-lg font-semibold text-white
                  transition-all duration-200 flex items-center justify-center gap-2
                  ${!file || uploading
                    ? 'bg-gray-400 cursor-not-allowed'
                    : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-lg hover:shadow-xl'
                  }
                `}
              >
                {uploading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Processing... {progress}%
                  </>
                ) : (
                  <>
                    <Youtube className="w-5 h-5" />
                    Upload & Publish to YouTube
                  </>
                )}
              </button>
            </form>
          </div>

          {/* Right Column - Progress & Results */}
          <div className="space-y-6">
            
            {/* Progress */}
            {uploading && (
              <div className="bg-white rounded-2xl shadow-lg p-6">
                <h2 className="text-xl font-bold mb-4">Processing</h2>
                
                <div className="space-y-4">
                  <div className="flex items-center gap-3">
                    <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />
                    <span className="text-gray-700">
                      {progress < 30 ? 'Uploading video...' :
                       progress < 50 ? 'AI generating content...' :
                       progress < 80 ? 'Optimizing video...' :
                       'Publishing to YouTube...'}
                    </span>
                  </div>
                  
                  {/* Progress Bar */}
                  <div className="w-full bg-gray-200 rounded-full h-3">
                    <div
                      className="bg-gradient-to-r from-blue-600 to-purple-600 h-3 rounded-full transition-all duration-300"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                  
                  <p className="text-sm text-gray-500">
                    This may take 1-3 minutes...
                  </p>
                </div>
              </div>
            )}

            {/* Success Result */}
            {result && result.status === 'success' && (
              <div className="bg-white rounded-2xl shadow-lg p-6 border-2 border-green-200">
                <div className="flex items-center gap-2 mb-4">
                  <CheckCircle2 className="w-6 h-6 text-green-600" />
                  <h2 className="text-xl font-bold text-green-600">Upload Successful!</h2>
                </div>

                {/* YouTube Result */}
                {result.data?.upload_results?.youtube?.status === 'success' && (
                  <div className="space-y-4">
                    <div className="flex items-center gap-2 p-3 bg-red-50 rounded-lg">
                      <Youtube className="w-5 h-5 text-red-600" />
                      <span className="font-medium text-gray-700">YouTube Shorts</span>
                    </div>

                    <div className="space-y-2">
                      <a
                        href={result.data.upload_results.youtube.shorts_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="block p-4 bg-gradient-to-r from-red-50 to-pink-50 rounded-lg hover:shadow-md transition-shadow"
                      >
                        <p className="text-sm text-gray-600 mb-1">Shorts URL:</p>
                        <p className="text-blue-600 hover:text-blue-700 font-medium break-all">
                          {result.data.upload_results.youtube.shorts_url}
                        </p>
                      </a>

                      <div className="p-4 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600 mb-1">Video ID:</p>
                        <p className="text-gray-800 font-mono text-sm">
                          {result.data.upload_results.youtube.video_id}
                        </p>
                      </div>
                    </div>

                    {/* AI Generated Content */}
                    {result.data?.ai_content && (
                      <div className="mt-6 space-y-3">
                        <h3 className="font-semibold text-gray-700">AI Generated Content:</h3>
                        
                        <div className="p-3 bg-blue-50 rounded-lg">
                          <p className="text-xs text-gray-600 mb-1">Caption:</p>
                          <p className="text-sm text-gray-800">{result.data.ai_content.caption}</p>
                        </div>

                        <div className="p-3 bg-purple-50 rounded-lg">
                          <p className="text-xs text-gray-600 mb-1">Hashtags:</p>
                          <p className="text-sm text-gray-800">
                            #{result.data.ai_content.hashtags?.slice(0, 10).join(' #')}
                          </p>
                        </div>
                      </div>
                    )}

                    <button
                      onClick={reset}
                      className="w-full mt-4 py-2 px-4 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg font-medium transition-colors"
                    >
                      Upload Another Video
                    </button>
                  </div>
                )}
              </div>
            )}

            {/* Error */}
            {error && (
              <div className="bg-white rounded-2xl shadow-lg p-6 border-2 border-red-200">
                <div className="flex items-center gap-2 mb-4">
                  <XCircle className="w-6 h-6 text-red-600" />
                  <h2 className="text-xl font-bold text-red-600">Upload Failed</h2>
                </div>
                <p className="text-gray-700 mb-4">{error}</p>
                <button
                  onClick={() => setError(null)}
                  className="w-full py-2 px-4 bg-red-100 hover:bg-red-200 text-red-700 rounded-lg font-medium transition-colors"
                >
                  Dismiss
                </button>
              </div>
            )}

            {/* Info Card */}
            {!uploading && !result && !error && (
              <div className="bg-gradient-to-br from-blue-50 to-purple-50 rounded-2xl shadow-lg p-6">
                <h2 className="text-xl font-bold mb-4">How It Works</h2>
                <ol className="space-y-3 text-gray-700">
                  <li className="flex gap-3">
                    <span className="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">1</span>
                    <span>Upload your video file</span>
                  </li>
                  <li className="flex gap-3">
                    <span className="flex-shrink-0 w-6 h-6 bg-purple-600 text-white rounded-full flex items-center justify-center text-sm font-bold">2</span>
                    <span>AI generates engaging caption & hashtags</span>
                  </li>
                  <li className="flex gap-3">
                    <span className="flex-shrink-0 w-6 h-6 bg-pink-600 text-white rounded-full flex items-center justify-center text-sm font-bold">3</span>
                    <span>Video optimized for YouTube Shorts</span>
                  </li>
                  <li className="flex gap-3">
                    <span className="flex-shrink-0 w-6 h-6 bg-red-600 text-white rounded-full flex items-center justify-center text-sm font-bold">4</span>
                    <span>Auto-published to YouTube</span>
                  </li>
                </ol>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-16 py-6 text-center text-gray-600 text-sm">
        <p>Powered by AI • FastAPI • React • Tailwind CSS</p>
      </footer>
    </div>
  )
}

export default App