import React, { useState, useRef } from 'react';
import { UploadIcon } from './icons/Icons';

interface AddKnownFaceProps {
  onFaceAdded: () => void;
}

const AddKnownFace: React.FC<AddKnownFaceProps> = ({ onFaceAdded }) => {
  const [name, setName] = useState('');
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setImageFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreviewUrl(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (name && previewUrl) {
      const knownFaces = JSON.parse(localStorage.getItem('knownFaces') || '[]');
      const newFace = {
        id: `known-face-${Date.now()}`,
        name,
        imageDataUrl: previewUrl
      };
      localStorage.setItem('knownFaces', JSON.stringify([...knownFaces, newFace]));
      
      // Reset form
      setName('');
      setImageFile(null);
      setPreviewUrl(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
      
      onFaceAdded();
    }
  };

  return (
    <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
      <h3 className="text-lg font-semibold text-slate-200 mb-4">Ajouter un visage connu</h3>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="name" className="block text-sm font-medium text-slate-400">
            Nom
          </label>
          <input
            type="text"
            id="name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="mt-1 block w-full rounded-md border-slate-600 bg-slate-800 text-slate-200 shadow-sm focus:border-cyan-500 focus:ring-cyan-500 sm:text-sm"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-400">
            Photo
          </label>
          <div className="mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-slate-600 border-dashed rounded-md hover:border-cyan-500 transition-colors">
            <div className="space-y-1 text-center">
              {!previewUrl ? (
                <>
                  <UploadIcon className="mx-auto h-12 w-12 text-slate-400" />
                  <div className="flex text-sm text-slate-400">
                    <label
                      htmlFor="file-upload"
                      className="relative cursor-pointer rounded-md font-medium text-cyan-400 hover:text-cyan-300 focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-cyan-500"
                    >
                      <span>Télécharger un fichier</span>
                      <input
                        id="file-upload"
                        ref={fileInputRef}
                        type="file"
                        className="sr-only"
                        accept="image/*"
                        onChange={handleFileSelect}
                        required={!previewUrl}
                      />
                    </label>
                  </div>
                  <p className="text-xs text-slate-500">PNG, JPG jusqu'à 10MB</p>
                </>
              ) : (
                <div className="relative">
                  <img
                    src={previewUrl}
                    alt="Preview"
                    className="max-h-32 mx-auto rounded"
                  />
                  <button
                    type="button"
                    onClick={() => {
                      setPreviewUrl(null);
                      setImageFile(null);
                      if (fileInputRef.current) {
                        fileInputRef.current.value = '';
                      }
                    }}
                    className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full p-1 text-xs hover:bg-red-600 transition-colors"
                  >
                    ×
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        <button
          type="submit"
          disabled={!name || !previewUrl}
          className="w-full px-4 py-2 bg-cyan-600 text-white font-medium rounded-lg hover:bg-cyan-500 disabled:bg-cyan-800 disabled:text-slate-400 disabled:cursor-not-allowed transition-colors"
        >
          Ajouter
        </button>
      </form>
    </div>
  );
};

export default AddKnownFace;