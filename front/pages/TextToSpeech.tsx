import React, { useState, useCallback, useRef } from 'react';
import { Page } from '../types';
import { SoundIcon } from '../components/icons/Icons';
import { apiService } from '../utils/api';

const TextToSpeech: React.FC = () => {
  const [inputText, setInputText] = useState('Saisissez votre texte ici pour le convertir en parole...');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  const handleGenerateAndPlay = useCallback(async () => {
    if (!inputText.trim()) return;
    
    if (audioRef.current) {
      audioRef.current.pause();
    }
    
    setIsLoading(true);
    setError(null);
    setAudioUrl(null);

    try {
      const result = await apiService.textToSpeech(inputText);
      
      if (result.error) {
        throw new Error(result.error);
      }

      setAudioUrl(result.audio_url);
      
      if (audioRef.current) {
        audioRef.current.src = result.audio_url;
        audioRef.current.play();
      }

    } catch (err: any) {
      setError(err.message || 'Échec de la génération de la parole. Veuillez réessayer.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [inputText]);

  return (
    <div className="max-w-4xl mx-auto">
      <header className="mb-8">
        <h1 className="text-4xl font-bold text-cyan-400 tracking-tight">{Page.TextToSpeech}</h1>
        <p className="mt-2 text-slate-400">Convertissez du texte écrit en parole réaliste.</p>
      </header>
      <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
        <textarea
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="Saisissez le texte à convertir en parole..."
          className="w-full bg-slate-800 border border-slate-600 text-white rounded-lg p-4 resize-y h-48 focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500 transition"
        />
        <div className="mt-6 space-y-4">
          <div className="flex justify-center">
            <button
              onClick={handleGenerateAndPlay}
              disabled={isLoading || !inputText.trim()}
              className="w-full max-w-xs px-6 py-3 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 disabled:bg-cyan-800 disabled:text-slate-400 disabled:cursor-not-allowed transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-cyan-500/20 disabled:scale-100 flex items-center justify-center gap-2"
            >
              {isLoading ? (
                  <>
                  <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Génération en cours...
                  </>
              ) : (
                  <>
                  <SoundIcon className="h-5 w-5" />
                  Générer & Jouer
                  </>
              )}
            </button>
          </div>
          {audioUrl && (
            <div className="flex justify-center">
              <audio ref={audioRef} controls className="w-full max-w-xs">
                <source src={audioUrl} type="audio/wav" />
                Votre navigateur ne supporte pas l'élément audio.
              </audio>
            </div>
          )}
          {error && <p className="text-center text-red-400">{error}</p>}
        </div>
      </div>
    </div>
  );
};

export default TextToSpeech;