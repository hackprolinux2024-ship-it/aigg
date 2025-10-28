import React, { useState, useRef, useCallback } from 'react';
import { Page, DetectedObject } from '../types';
import { UploadIcon } from '../components/icons/Icons';
import { apiService } from '../utils/api';

const ObjectRecognition: React.FC = () => {
  const [imageSrc, setImageSrc] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [results, setResults] = useState<DetectedObject[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const imageRef = useRef<HTMLImageElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setResults([]);
      setError(null);
      const reader = new FileReader();
      reader.onload = (event) => {
        setImageSrc(event.target?.result as string);
      };
      reader.readAsDataURL(selectedFile);
    }
  };

  const handleRecognize = useCallback(async () => {
    if (!file) return;

    setIsLoading(true);
    setError(null);
    setResults([]);

    try {
      const response = await apiService.detectObjects(file);
      if (!response.success) {
        throw new Error(response.error);
      }
      
      setResults(response.detections.map(detection => ({
        label: detection.label,
        box: {
          x: detection.bbox[0],
          y: detection.bbox[1],
          width: detection.bbox[2] - detection.bbox[0],
          height: detection.bbox[3] - detection.bbox[1]
        }
      })));
    } catch (err: any) {
      setError(err.message || 'Échec de la reconnaissance des objets. Veuillez réessayer.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [file]);
  
  return (
    <div className="max-w-4xl mx-auto">
      <header className="mb-8">
        <h1 className="text-4xl font-bold text-cyan-400 tracking-tight">{Page.ObjectRecognition}</h1>
        <p className="mt-2 text-slate-400">Téléchargez une image pour identifier et localiser des objets à l'intérieur.</p>
      </header>
      <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
        <div className="flex flex-col items-center space-y-6">
          {!imageSrc && (
            <div className="w-full p-8 border-2 border-dashed border-slate-600 rounded-xl text-center hover:border-cyan-500 transition-colors cursor-pointer bg-slate-800/50">
              <label htmlFor="file-upload" className="cursor-pointer">
                <UploadIcon className="mx-auto h-12 w-12 text-slate-400" />
                <span className="mt-2 block text-sm font-semibold text-slate-200">
                  Cliquez pour télécharger ou glissez-déposez
                </span>
                <span className="mt-1 block text-xs text-slate-500">
                  PNG, JPG, ou autres formats d'image
                </span>
              </label>
              <input
                id="file-upload"
                name="file-upload"
                type="file"
                className="sr-only"
                accept="image/*"
                onChange={handleFileChange}
              />
            </div>
          )}
          
          {imageSrc && (
            <div className="w-full">
              <div className="relative">
                <img
                  ref={imageRef}
                  src={imageSrc}
                  alt="Upload preview"
                  className="max-w-full h-auto rounded-lg shadow-md"
                />
                {results.map((obj, index) => {
                  if (!imageRef.current) return null;
                  const box = obj.box;
                  const { width: imageWidth, height: imageHeight } = imageRef.current.getBoundingClientRect();
                  return (
                    <div
                      key={index}
                      className="absolute border-2 border-cyan-400 bg-cyan-400/20 rounded-sm"
                      style={{
                        left: `${box.x * imageWidth}px`,
                        top: `${box.y * imageHeight}px`,
                        width: `${(box.width) * imageWidth}px`,
                        height: `${(box.height) * imageHeight}px`,
                      }}
                    >
                      <span className="bg-cyan-500 text-white text-xs font-bold p-1 absolute -top-5 left-0 rounded-sm">{obj.label}</span>
                    </div>
                  );
                })}
              </div>
              <div className="mt-4 text-center">
                 <button onClick={() => {setImageSrc(null); setFile(null); setResults([]);}} className="text-sm text-slate-400 hover:text-white transition-colors">Choisir une autre image</button>
              </div>
            </div>
          )}
          
          {file && (
            <button
              onClick={handleRecognize}
              disabled={isLoading}
              className="w-full max-w-xs px-6 py-3 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 disabled:bg-cyan-800 disabled:text-slate-400 disabled:cursor-not-allowed transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-cyan-500/20 disabled:scale-100"
            >
              {isLoading ? 'Reconnaissance en cours...' : 'Reconnaître les objets'}
            </button>
          )}
        </div>
        {error && <p className="mt-4 text-center text-red-400">{error}</p>}
      </div>
    </div>
  );
};

export default ObjectRecognition;