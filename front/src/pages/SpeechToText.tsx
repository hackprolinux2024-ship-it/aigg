import React, { useState, useRef } from 'react';
import { apiService } from '../services/api';

const SpeechToText: React.FC = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [transcription, setTranscription] = useState('');
  const [error, setError] = useState<string | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          sampleRate: 16000,
          echoCancellation: true,
          noiseSuppression: true,
        }
      });
      
      // Vérifier les formats supportés
      const mimeType = MediaRecorder.isTypeSupported('audio/wav') 
        ? 'audio/wav' 
        : MediaRecorder.isTypeSupported('audio/webm') 
          ? 'audio/webm' 
          : 'audio/mp4';

      mediaRecorderRef.current = new MediaRecorder(stream, {
        mimeType: mimeType,
        audioBitsPerSecond: 128000
      });

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(chunksRef.current, { type: mimeType });
        chunksRef.current = [];

        // Créer un fichier à partir du blob avec l'extension appropriée
        const extension = mimeType.split('/')[1];
        const file = new File([audioBlob], `recording.${extension}`, { type: mimeType });

        try {
          const formData = new FormData();
          formData.append('audio', file);
          formData.append('language', 'fr-FR');

          const response = await apiService.transcribeAudio(formData);
          if (response.success && response.text) {
            setTranscription(response.text);
            setError(null);
          } else {
            setError(response.error || 'Erreur lors de la transcription');
          }
        } catch (err) {
          setError('Erreur lors de l\'envoi de l\'audio');
          console.error('Error:', err);
        }
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setError(null);

    } catch (err) {
      setError('Erreur lors de l\'accès au microphone');
      console.error('Error:', err);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-8 rounded-2xl shadow-2xl shadow-black/20">
        <h1 className="text-3xl font-bold text-cyan-400 mb-6">Transcription Vocale</h1>
        
        <div className="space-y-6">
          <div className="flex justify-center">
            <button
              onClick={isRecording ? stopRecording : startRecording}
              className={`px-8 py-4 rounded-full font-semibold transition-all duration-300 ${
                isRecording
                  ? 'bg-red-600 hover:bg-red-700 text-white animate-pulse'
                  : 'bg-cyan-600 hover:bg-cyan-700 text-white'
              }`}
            >
              {isRecording ? 'Arrêter l\'enregistrement' : 'Démarrer l\'enregistrement'}
            </button>
          </div>

          {error && (
            <div className="p-4 bg-red-100/10 border border-red-400 text-red-400 rounded-lg">
              {error}
            </div>
          )}

          {transcription && (
            <div className="bg-slate-800/50 p-6 rounded-xl border border-slate-700">
              <h3 className="text-lg font-semibold text-slate-200 mb-3">Transcription :</h3>
              <p className="text-slate-300 whitespace-pre-wrap">{transcription}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SpeechToText;