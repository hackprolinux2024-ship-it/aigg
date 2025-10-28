import React, { useState, useCallback } from 'react';
import { Page } from '../types';
import { apiService } from '../utils/api';

const TextSummarization: React.FC = () => {
  const [inputText, setInputText] = useState('');
  const [summarizedText, setSummarizedText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSummarize = useCallback(async () => {
    if (!inputText.trim()) return;

    setIsLoading(true);
    setError(null);
    setSummarizedText('');

    try {
      const response = await apiService.summarizeText(inputText);
      if (!response.success) {
        throw new Error(response.error);
      }
      setSummarizedText(response.summary);
    } catch (err: any) {
      setError(err.message || 'Échec du résumé du texte. Veuillez réessayer.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [inputText]);

  return (
    <div className="max-w-4xl mx-auto">
      <header className="mb-8">
        <h1 className="text-4xl font-bold text-cyan-400 tracking-tight">{Page.TextSummarization}</h1>
        <p className="mt-2 text-slate-400">Condensez de longs articles ou documents en résumés concis.</p>
      </header>
      <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
        <textarea
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="Collez un long texte ici pour obtenir un résumé..."
          className="w-full bg-slate-800 border border-slate-600 text-white rounded-lg p-4 resize-y h-64 focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500 transition"
        />
        <div className="mt-6 flex justify-center">
            <button
                onClick={handleSummarize}
                disabled={isLoading || !inputText.trim()}
                className="w-full max-w-xs px-6 py-3 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 disabled:bg-cyan-800 disabled:text-slate-400 disabled:cursor-not-allowed transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-cyan-500/20 disabled:scale-100"
            >
                {isLoading ? 'Résumé en cours...' : 'Résumer'}
            </button>
        </div>
        {error && <p className="mt-4 text-center text-red-400">{error}</p>}
        {summarizedText && (
          <div className="mt-8 pt-6 border-t border-slate-700">
            <h2 className="text-2xl font-semibold text-slate-200 mb-3">Résumé</h2>
            <div className="bg-slate-900 p-4 rounded-lg border border-slate-700 prose prose-invert prose-p:text-slate-300 max-w-none">
              <p className="whitespace-pre-wrap">{summarizedText}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default TextSummarization;