import React from 'react';
import { KnownFace } from '../types';

interface KnownFacesVaultProps {
  knownFaces: KnownFace[];
  onRemoveFace: (id: string) => void;
}

const KnownFacesVault: React.FC<KnownFacesVaultProps> = ({ knownFaces, onRemoveFace }) => {
  return (
    <div className="bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
      <h3 className="text-lg font-semibold text-slate-200 mb-4">Vault des visages connus</h3>
      {knownFaces.length === 0 ? (
        <p className="text-slate-400 text-sm">Aucun visage enregistré dans le vault.</p>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {knownFaces.map((face) => (
            <div
              key={face.id}
              className="flex items-center space-x-4 p-3 bg-slate-800/50 rounded-lg border border-slate-700"
            >
              <img
                src={face.imageDataUrl}
                alt={face.name}
                className="w-12 h-12 object-cover rounded-full border border-slate-600"
              />
              <div className="flex-1">
                <h4 className="text-slate-200 font-medium">{face.name}</h4>
                <p className="text-xs text-slate-400">ID: {face.id}</p>
              </div>
              <button
                onClick={() => onRemoveFace(face.id)}
                className="p-2 text-slate-400 hover:text-red-400 transition-colors"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  className="h-5 w-5"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                >
                  <path
                    fillRule="evenodd"
                    d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z"
                    clipRule="evenodd"
                  />
                </svg>
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default KnownFacesVault;