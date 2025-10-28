import React, { useState, useCallback } from 'react';
import { Page } from '../types';
import { SwapIcon } from '../components/icons/Icons';
import { apiService } from '../utils/api';

const languages = [
  { code: 'en', name: 'Anglais' },
  { code: 'fr', name: 'Français' },
  { code: 'es', name: 'Espagnol' },
  { code: 'de', name: 'Allemand' },
  { code: 'it', name: 'Italien' },
];

const TextTranslation: React.FC = () => {
  const [inputText, setInputText] = useState('');
  const [translatedText, setTranslatedText] = useState('');
  const [sourceLang, setSourceLang] = useState('en');
  const [targetLang, setTargetLang] = useState('fr');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleTranslate = useCallback(async () => {
    if (!inputText.trim()) return;

    setIsLoading(true);
    setError(null);
    setTranslatedText('');

    try {
      const result = await apiService.translateText(inputText, sourceLang, targetLang);
      if (!result.success) {
        throw new Error(result.error);
      }
      setTranslatedText(result.translated_text || '');
    } catch (err: any) {
      setError(err.message || 'Échec de la traduction du texte. Veuillez réessayer.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [inputText, sourceLang, targetLang]);

  const swapLanguages = () => {
      setSourceLang(targetLang);
      setTargetLang(sourceLang);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <header className="mb-8">
        <h1 className="text-4xl font-bold text-cyan-400 tracking-tight">{Page.TextTranslation}</h1>
        <p className="mt-2 text-slate-400">Traduisez instantanément du texte entre de nombreuses langues.</p>
      </header>
      <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
          <div className="flex flex-col space-y-4">
            <label htmlFor="source-lang" className="font-semibold text-slate-300">De</label>
            <select
              id="source-lang"
              value={sourceLang}
              onChange={(e) => setSourceLang(e.target.value)}
              className="bg-slate-800 border border-slate-600 text-white rounded-lg p-3 focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500 transition"
            >
              {languages.map(lang => <option key={lang.code} value={lang.code}>{lang.name}</option>)}
            </select>
            <textarea
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="Saisissez le texte à traduire..."
              className="flex-grow bg-slate-800 border border-slate-600 text-white rounded-lg p-3 resize-none focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500 h-48 transition"
            />
          </div>
          <div className="flex flex-col space-y-4">
            <label htmlFor="target-lang" className="font-semibold text-slate-300">À</label>
             <select
              id="target-lang"
              value={targetLang}
              onChange={(e) => setTargetLang(e.target.value)}
              className="bg-slate-800 border border-slate-600 text-white rounded-lg p-3 focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500 transition"
            >
              {languages.map(lang => <option key={lang.code} value={lang.code}>{lang.name}</option>)}
            </select>
            <textarea
              value={translatedText}
              readOnly
              placeholder="La traduction apparaîtra ici..."
              className="flex-grow bg-slate-900 border border-slate-700 text-slate-300 rounded-lg p-3 resize-none cursor-not-allowed h-48"
            />
          </div>
        </div>
        <div className="mt-8 flex flex-col sm:flex-row justify-center items-center gap-4">
            <button onClick={swapLanguages} className="p-3 bg-slate-700 rounded-full hover:bg-slate-600 transition-colors" aria-label="Inverser les langues">
                <SwapIcon className="h-6 w-6"/>
            </button>
            <button
                onClick={handleTranslate}
                disabled={isLoading || !inputText.trim()}
                className="w-full max-w-xs px-6 py-3 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 disabled:bg-cyan-800 disabled:text-slate-400 disabled:cursor-not-allowed transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-cyan-500/20 disabled:scale-100"
            >
                {isLoading ? 'Traduction en cours...' : 'Traduire'}
            </button>
        </div>
        {error && <p className="mt-4 text-center text-red-400">{error}</p>}
      </div>
    </div>
  );
};

export default TextTranslation;