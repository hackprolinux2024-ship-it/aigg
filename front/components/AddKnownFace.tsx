import React, { useState, useRef } from 'react';
import { UploadIcon } from './icons/Icons';
import { apiService } from '../utils/api';

interface AddKnownFaceProps {
  onFaceAdded: () => void;
}

const AddKnownFace: React.FC<AddKnownFaceProps> = ({ onFaceAdded }) => {
  const [name, setName] = useState('');
  const [image, setImage] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setImage(file);
      const reader = new FileReader();
      reader.onload = () => setPreview(reader.result as string);
      reader.readAsDataURL(file);
      setError(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!image || !name.trim()) {
      setError('Veuillez fournir une image et un nom');
      return;
    }

    setIsLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('image', image);
    formData.append('name', name.trim());

    try {
      const response = await apiService.addKnownFace(formData);
      if (!response.success) {
        throw new Error(response.error);
      }

      // Réinitialiser le formulaire
      setName('');
      setImage(null);
      setPreview(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
      onFaceAdded();
    } catch (err: any) {
      setError(err.message || 'Erreur lors de l\'ajout du visage. Veuillez réessayer.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
      <h2 className="text-xl font-bold text-cyan-300 mb-4">Ajouter un nouveau visage</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Nom de la personne
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full bg-slate-800 border border-slate-600 text-white rounded-lg p-2 focus:ring-2 focus:ring-cyan-500 focus:border-cyan-500"
            placeholder="Entrez le nom..."
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Photo du visage
          </label>
          {!preview ? (
            <div className="border-2 border-dashed border-slate-600 rounded-lg p-4 text-center hover:border-cyan-500 transition-colors cursor-pointer">
              <label htmlFor="face-upload" className="cursor-pointer">
                <UploadIcon className="mx-auto h-12 w-12 text-slate-400" />
                <span className="mt-2 block text-sm font-medium text-slate-300">
                  Cliquez pour télécharger
                </span>
                <span className="mt-1 block text-xs text-slate-500">
                  PNG, JPG (max. 10MB)
                </span>
              </label>
              <input
                id="face-upload"
                type="file"
                ref={fileInputRef}
                className="sr-only"
                accept="image/*"
                onChange={handleImageChange}
              />
            </div>
          ) : (
            <div className="relative">
              <img
                src={preview}
                alt="Preview"
                className="max-h-64 rounded-lg mx-auto"
              />
              <button
                type="button"
                onClick={() => {
                  setImage(null);
                  setPreview(null);
                  if (fileInputRef.current) {
                    fileInputRef.current.value = '';
                  }
                }}
                className="absolute top-2 right-2 bg-red-600/80 rounded-full p-1 hover:bg-red-500"
              >
                <XIcon className="w-5 h-5 text-white" />
              </button>
            </div>
          )}
        </div>

        {error && (
          <div className="text-red-400 text-sm">{error}</div>
        )}

        <button
          type="submit"
          disabled={isLoading || !image || !name.trim()}
          className="w-full px-4 py-2 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 disabled:bg-slate-600 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? 'Ajout en cours...' : 'Ajouter au vault'}
        </button>
      </form>
    </div>
  );
};

export default AddKnownFace;