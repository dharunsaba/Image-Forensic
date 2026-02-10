import { useState } from 'react';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
      setResult(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a file first.");
      return;
    }

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Failed to analyze document.');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 font-sans">
      {/* Header */}
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-white font-bold">
              A
            </div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">
              Document <span className="text-blue-600">Forensics</span>
            </h1>
          </div>
          <div className="text-sm font-medium text-slate-500">v1.0.0</div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">

          {/* Left Column: Upload & Controls */}
          <div className="lg:col-span-4 space-y-6">
            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
              <h2 className="text-lg font-semibold text-slate-900 mb-4">Analyze Document</h2>

              <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center bg-slate-50 hover:bg-slate-100 transition-colors cursor-pointer relative">
                <input
                  type="file"
                  onChange={handleFileChange}
                  accept=".pdf,.png,.jpg,.jpeg"
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                <div className="space-y-2">
                  <div className="mx-auto w-12 h-12 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center">
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                    </svg>
                  </div>
                  <p className="text-sm font-medium text-slate-900">
                    {file ? file.name : "Click to upload or drag and drop"}
                  </p>
                  <p className="text-xs text-slate-500">PDF, PNG, JPG up to 10MB</p>
                </div>
              </div>

              {error && (
                <div className="mt-4 p-3 bg-red-50 text-red-700 text-sm rounded-lg flex items-center gap-2">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                  {error}
                </div>
              )}

              <button
                onClick={handleUpload}
                disabled={!file || loading}
                className={`mt-6 w-full py-3 px-4 rounded-xl text-white font-medium shadow-lg shadow-blue-500/30 transition-all transform active:scale-95 flex items-center justify-center gap-2
                  ${!file || loading ? 'bg-slate-400 cursor-not-allowed shadow-none' : 'bg-blue-600 hover:bg-blue-700'}
                `}
              >
                {loading ? (
                  <>
                    <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Processing...
                  </>
                ) : (
                  "Run Analysis"
                )}
              </button>
            </div>
          </div>

          {/* Right Column: Results */}
          <div className="lg:col-span-8">
            {result ? (
              <div className="space-y-6">
                {/* Stats Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className={`p-6 rounded-2xl shadow-sm border border-slate-100 ${result.verdict === 'Tampered' || result.verdict === 'High' ? 'bg-red-50 text-red-700' :
                    result.verdict === 'Medium' ? 'bg-orange-50 text-orange-700' :
                      'bg-green-50 text-green-700'
                    }`}>
                    <p className="text-sm font-medium opacity-80">Verdict</p>
                    <p className="text-2xl font-bold mt-1">{result.verdict}</p>
                  </div>

                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                    <p className="text-sm font-medium text-slate-500">Tamper Confidence</p>
                    <p className="text-2xl font-bold text-slate-900 mt-1">
                      {result.confidence_score ? (result.confidence_score * 100).toFixed(1) : 0}%
                    </p>
                  </div>

                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                    <p className="text-sm font-medium text-slate-500">AI Analysis</p>
                    <p className="text-sm font-bold text-slate-900 mt-1 line-clamp-3">
                      {result.ai_reason || "No reasoning provided."}
                    </p>
                  </div>
                </div>

                {/* Flags Section */}
                {result.pipeline_flags && result.pipeline_flags.length > 0 && (
                  <div className="bg-red-50 border border-red-100 rounded-2xl p-6">
                    <h3 className="font-semibold text-red-800 mb-2">Detected Anomalies</h3>
                    <ul className="list-disc list-inside text-sm text-red-700 space-y-1">
                      {result.pipeline_flags.map((flag, i) => (
                        <li key={i}>{flag}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Analyzed Image Visualization */}
                {result.analyzed_filename && (
                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                    <h3 className="font-semibold text-slate-900 mb-4">Tamper Visualization</h3>
                    <div className="relative rounded-xl overflow-hidden border border-slate-200">
                      <img
                        src={`http://localhost:8000/uploads/${result.analyzed_filename}`}
                        alt="Analyzed Document"
                        className="w-full h-auto object-contain"
                      />
                    </div>
                    <p className="text-sm text-slate-500 mt-2">Red boxes indicate regions with high likelihood of AI generation.</p>
                  </div>
                )}

                {/* Heatmap Visualization */}
                <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
                  <div className="p-4 border-b border-slate-100 flex justify-between items-center bg-slate-50">
                    <h3 className="font-semibold text-slate-900">Analysis Heatmap</h3>
                    <span className="text-xs font-medium px-2 py-1 bg-white border border-slate-200 rounded text-slate-500">
                      {result.filename}
                    </span>
                  </div>
                  <div className="bg-slate-100 p-4 flex justify-center min-h-[400px]">
                    {result.heatmap ? (
                      <img
                        src={`data:image/jpeg;base64,${result.heatmap}`}
                        alt="Heatmap"
                        className="max-w-full h-auto rounded shadow-sm object-contain"
                      />
                    ) : (
                      <div className="flex items-center justify-center text-slate-400">
                        No image data available
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ) : (
              // Empty State
              <div className="h-full min-h-[400px] flex items-center justify-center bg-white rounded-2xl border border-dashed border-slate-300">
                <div className="text-center max-w-sm mx-auto p-6">
                  <div className="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg className="w-8 h-8 text-slate-300" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                  </div>
                  <h3 className="text-lg font-medium text-slate-900">No Analysis Results</h3>
                  <p className="text-slate-500 mt-2">Upload a document to see risk analysis, forgery heatmap, and detailed metrics.</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
