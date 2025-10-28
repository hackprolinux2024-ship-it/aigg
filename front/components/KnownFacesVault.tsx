import React from 'react';
import { InfoIcon, XIcon } from './icons/Icons';
import { KnownFace } from '../types';

interface KnownFacesVaultProps {
  knownFaces: KnownFace[];
  onRemoveFace: (id: string) => void;
}

const KnownFacesVault: React.FC<KnownFacesVaultProps> = ({ knownFaces, onRemoveFace }) => {
  return (
    <div className="bg-slate-900/80 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-inner shadow-black/50 flex flex-col">
      <h2 className="text-xl font-bold text-cyan-300 mb-4 text-center">Vault Sécurisé (Simulation)</h2>
      <div className="flex items-start gap-2 text-xs text-amber-400 bg-amber-900/50 p-2 rounded-md mb-4">
        <InfoIcon className="w-6 h-6 flex-shrink-0"/>
        <p>Ceci est une simulation uniquement dans le navigateur utilisant le stockage local. Ce n'est PAS sécurisé. Ne stockez pas de données sensibles.</p>
      </div>
      <div className="flex-1 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-2 gap-4 overflow-y-auto max-h-96 pr-2">
        {knownFaces.length > 0 ? knownFaces.map(face => (
          <div key={face.id} className="relative group aspect-square">
            <img src={face.imageDataUrl} alt={face.name} className="w-full h-full object-cover rounded-md" />
            <div className="absolute bottom-0 left-0 right-0 p-2 text-center text-sm bg-gradient-to-t from-black/80 to-transparent text-white font-semibold">
              {face.name}
            </div>
            <button 
              onClick={() => onRemoveFace(face.id)} 
              className="absolute top-1 right-1 bg-red-600/80 rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-500"
            >
              <XIcon className="w-4 h-4 text-white"/>
            </button>
          </div>
        )) : (
          <p className="col-span-full text-center text-slate-400 self-center">
            Aucun visage enregistré pour le moment.
          </p>
        )}
      </div>
    </div>
  );
};

export default KnownFacesVault;