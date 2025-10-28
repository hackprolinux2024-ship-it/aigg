import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Page } from '../types';
import { apiService } from '../utils/api';

const SpeechToText: React.FC = () => {
    const [isRecording, setIsRecording] = useState(false);
    const [transcription, setTranscription] = useState('');
    const [error, setError] = useState<string | null>(null);
    const [isProcessing, setIsProcessing] = useState(false);

    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const mediaStreamRef = useRef<MediaStream | null>(null);
    const audioChunksRef = useRef<Blob[]>([]);

    const stopRecording = useCallback(() => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
        }
        if (mediaStreamRef.current) {
            mediaStreamRef.current.getTracks().forEach(track => track.stop());
            mediaStreamRef.current = null;
        }
        setIsRecording(false);
    }, [isRecording]);

    const processAudioData = async (audioBlob: Blob) => {
        setIsProcessing(true);
        try {
            if (audioBlob.size === 0) {
                throw new Error('Aucun son détecté. Veuillez parler plus fort ou vérifier votre microphone.');
            }

            const response = await apiService.speechToText(audioBlob);
            if (!response.success) {
                throw new Error(response.error || 'Erreur lors de la transcription');
            }
            
            if (!response.text) {
                throw new Error('Aucun texte n\'a été détecté. Veuillez parler plus clairement.');
            }

            setTranscription(prev => {
                const newText = response.text || '';
                if (!prev) return newText;
                return prev + (prev.endsWith('.') ? ' ' : '. ') + newText;
            });
        } catch (err: any) {
            setError(err.message || 'Erreur lors de la transcription. Veuillez réessayer.');
            console.error('Speech to text error:', err);
        } finally {
            setIsProcessing(false);
            audioChunksRef.current = [];
        }
    };

    const startRecording = useCallback(async () => {
        setIsRecording(true);
        setError(null);
        setTranscription('');
        audioChunksRef.current = [];

        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                audio: {
                    channelCount: 1,
                    sampleRate: 16000,
                    echoCancellation: true,
                    noiseSuppression: true
                }
            });
            mediaStreamRef.current = stream;

            const mediaRecorder = new MediaRecorder(stream, {
                mimeType: 'audio/webm;codecs=opus',
                audioBitsPerSecond: 128000
            });
            mediaRecorderRef.current = mediaRecorder;

            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunksRef.current.push(event.data);
                }
            };

            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
                await processAudioData(audioBlob);
            };

            mediaRecorder.start(1000); // Collect data every second
        } catch (err) {
            console.error('Failed to start recording:', err);
            setError('Impossible d\'accéder au microphone. Veuillez accorder la permission et réessayer.');
            setIsRecording(false);
        }
    }, []);

    const handleToggleRecording = () => {
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    };
    
    useEffect(() => {
        return () => stopRecording();
    }, [stopRecording]);

    return (
        <div className="max-w-4xl mx-auto">
            <header className="mb-8">
                <h1 className="text-4xl font-bold text-cyan-400 tracking-tight">{Page.SpeechToText}</h1>
                <p className="mt-2 text-slate-400">Transcription en temps réel de vos paroles.</p>
            </header>
            <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
                <div className={`w-full bg-slate-900 border border-slate-700 text-slate-300 rounded-lg p-4 min-h-[12rem] transition-shadow duration-300 ${isRecording ? 'shadow-lg shadow-cyan-500/20 ring-2 ring-cyan-500' : ''}`}>
                    <p className="whitespace-pre-wrap">{transcription || 'Appuyez sur "Démarrer l\'enregistrement" et commencez à parler...'}</p>
                </div>
                <div className="mt-6 flex justify-center">
                    <button
                        onClick={handleToggleRecording}
                        disabled={isProcessing}
                        className={`w-full max-w-xs px-6 py-3 text-white font-bold rounded-lg 
                            ${isRecording ? 'bg-red-600 hover:bg-red-500' : 'bg-cyan-600 hover:bg-cyan-500'} 
                            ${isProcessing ? 'bg-gray-600 cursor-not-allowed' : ''} 
                            transition-all duration-300 transform hover:scale-105 shadow-lg 
                            ${isRecording ? 'hover:shadow-red-500/20' : 'hover:shadow-cyan-500/20'} 
                            disabled:bg-gray-600 disabled:hover:scale-100 disabled:hover:shadow-none
                            flex items-center justify-center gap-2`}
                    >
                        {(isRecording || isProcessing) && (
                            <span className="relative flex h-3 w-3">
                                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-white opacity-75"></span>
                                <span className="relative inline-flex rounded-full h-3 w-3 bg-white"></span>
                            </span>
                        )}
                        {isProcessing ? 'Traitement en cours...' : 
                         isRecording ? 'Arrêter l\'enregistrement' : 'Démarrer l\'enregistrement'}
                    </button>
                </div>
                {error && <p className="mt-4 text-center text-red-400">{error}</p>}
            </div>
        </div>
    );
};

export default SpeechToText;