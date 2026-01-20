import { useState, useEffect, useRef, useCallback } from 'react';

export const useAudioStream = (url = "ws://localhost:8000/ws") => {
    const [isConnected, setIsConnected] = useState(false);
    const [isRecording, setIsRecording] = useState(false);
    const [transcript, setTranscript] = useState("");
    const [lastSource, setLastSource] = useState(null); // 'edge' or 'cloud'
    const socketRef = useRef(null);

    useEffect(() => {
        socketRef.current = new WebSocket(url);

        socketRef.current.onopen = () => {
            console.log("WebSocket Connected");
            setIsConnected(true);
        };

        socketRef.current.onmessage = (event) => {
            const data = JSON.parse(event.data);
            
            if (data.status) {
                // Status update
                return;
            }
            
            if (data.text) {
                // Determine how to update transcript
                // Ideally, backend sends "is_final" flag.
                // For simplicity, we just append or replace the last part.
                
                // Let's implement a simple append strategy for now,
                // relying on the Orchestrator to behave sensibly.
                // In a real app, we'd handle partial results better.
                
                if (data.is_final) {
                     setTranscript(prev => prev + " " + data.text);
                } else {
                     // Interim: Display in a separate 'interim' state or 
                     // just handling it in UI would be better.
                     // But here, let's just expose the latest "interim" text separately.
                     // Wait, the hook should return { finalized, interim }.
                }
            }
        };

        socketRef.current.onclose = () => {
             console.log("WebSocket Disconnected");
             setIsConnected(false);
             setIsRecording(false);
        };

        return () => {
            if (socketRef.current) {
                socketRef.current.close();
            }
        };
    }, [url]);

    // Re-implementing message handling to be more robust
    const [segments, setSegments] = useState([]); // Array of { text, id, source, isFinal }
    const [interim, setInterim] = useState("");

    useEffect(() => {
        if (!socketRef.current) return;
        
        socketRef.current.onmessage = (event) => {
            const data = JSON.parse(event.data);
            
            if (data.status) return;

            if (data.text) {
                setLastSource(data.source);
                if (data.is_final) {
                    setSegments(prev => [...prev, { text: data.text, source: data.source, id: Date.now() }]);
                    setInterim("");
                } else {
                    setInterim(data.text);
                }
            }
        };
    }, []);

    const startRecording = useCallback(() => {
        if (socketRef.current && isConnected) {
            socketRef.current.send(JSON.stringify({ command: "start" }));
            setIsRecording(true);
        }
    }, [isConnected]);

    const stopRecording = useCallback(() => {
        if (socketRef.current && isConnected) {
            socketRef.current.send(JSON.stringify({ command: "stop" }));
            setIsRecording(false);
        }
    }, [isConnected]);
    
    const clearTranscript = useCallback(() => {
        setSegments([]);
        setInterim("");
    }, []);

    return { 
        isConnected, 
        isRecording, 
        segments,
        interim, 
        lastSource,
        startRecording, 
        stopRecording,
        clearTranscript
    };
};
