import React, { useEffect, useRef } from 'react';

const CaptionBox = ({ segments, interim, isRecording }) => {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [segments, interim]);

  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-slate-900 rounded-lg shadow-inner min-h-[300px] max-h-[60vh] border border-slate-700">
      {segments.length === 0 && !interim && (
        <div className="text-slate-500 text-center italic mt-10">
          {isRecording ? "Listening..." : "Ready to caption."}
        </div>
      )}

      {segments.map((seg, idx) => (
        <div key={idx} className={`p-2 rounded ${seg.source === 'cloud' ? 'bg-indigo-900/30 border-l-4 border-indigo-500' : ''}`}>
           <span className="text-lg text-slate-200">{seg.text}</span>
           {seg.source === 'cloud' && (
             <span className="ml-2 text-xs text-indigo-400 uppercase tracking-wider font-bold">[Cloud Corrected]</span>
           )}
        </div>
      ))}
      
      {interim && (
        <div className="p-2 opacity-70">
           <span className="text-lg text-slate-400 italic">{interim}</span>
        </div>
      )}
      
      <div ref={endRef} />
    </div>
  );
};

export default CaptionBox;
