import React, { useState } from 'react';
import { useAudioStream } from './hooks/useAudioStream';
import CaptionBox from './components/CaptionBox';

function App() {
  const { 
    isConnected, 
    isRecording, 
    segments, 
    interim, 
    startRecording, 
    stopRecording, 
    clearTranscript 
  } = useAudioStream("ws://localhost:8000/ws");

  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 font-sans selection:bg-indigo-500 selection:text-white">
      {/* Header */}
      <header className="p-6 border-b border-slate-800 flex justify-between items-center bg-slate-950/80 backdrop-blur sticky top-0 z-10">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-indigo-500 rounded-lg flex items-center justify-center shadow-lg shadow-indigo-500/30">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
            </svg>
          </div>
          <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-indigo-400 to-cyan-400 bg-clip-text text-transparent">
            LiveSpeak
          </h1>
        </div>
        
        <div className="flex items-center space-x-4">
          <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-xs font-medium ${isConnected ? 'bg-green-900/30 text-green-400 border border-green-800' : 'bg-red-900/30 text-red-400 border border-red-800'}`}>
            <span className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></span>
            <span>{isConnected ? 'System Online' : 'Disconnected'}</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto p-6 space-y-6">
        {/* Controls */}
        <div className="flex items-center justify-between bg-slate-900/50 p-4 rounded-xl border border-slate-800 backdrop-blur-sm">
          <div className="flex items-center space-x-4">
            {!isRecording ? (
              <button 
                onClick={startRecording}
                disabled={!isConnected}
                className="group relative flex items-center space-x-2 px-6 py-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg transition-all shadow-lg shadow-indigo-900/40 disabled:opacity-50 disabled:cursor-not-allowed overflow-hidden"
              >
                 <div className="absolute inset-0 w-full h-full bg-gradient-to-r from-transparent via-white/10 to-transparent translate-x-[-100%] group-hover:animate-shimmer" />
                 <span className="relative font-semibold">Start Captioning</span>
              </button>
            ) : (
              <button 
                onClick={stopRecording}
                className="flex items-center space-x-2 px-6 py-3 bg-rose-600 hover:bg-rose-500 text-white rounded-lg transition-colors shadow-lg shadow-rose-900/40"
              >
                <span className="font-semibold">Stop</span>
              </button>
            )}
            
            <button 
              onClick={clearTranscript}
              className="px-4 py-2 text-sm text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
            >
              Clear
            </button>
          </div>
          
          <div className="text-right">
             <div className="text-xs text-slate-400 uppercase tracking-widest font-semibold mb-1">Status</div>
             <div className="text-sm font-medium text-slate-200">
               {isRecording ? "Listening & Processing..." : "Idle"}
             </div>
          </div>
        </div>

        {/* Captions Display */}
        <CaptionBox segments={segments} interim={interim} isRecording={isRecording} />
        
        {/* Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
            <div className="p-4 rounded-lg bg-slate-900/30 border border-slate-800 text-slate-400">
                <strong className="text-indigo-400 block mb-1">Edge AI</strong>
                Runs locally for instant feedback (&lt;500ms).
            </div>
            <div className="p-4 rounded-lg bg-slate-900/30 border border-slate-800 text-slate-400">
                <strong className="text-cyan-400 block mb-1">Cloud AI</strong>
                Activates automatically when confidence is low.
            </div>
            <div className="p-4 rounded-lg bg-slate-900/30 border border-slate-800 text-slate-400">
                <strong className="text-emerald-400 block mb-1">Hybrid Mode</strong>
                Best of both worlds: speed & accuracy.
            </div>
        </div>
      </main>
    </div>
  );
}

export default App;
