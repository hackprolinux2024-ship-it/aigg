import React, { useState, useRef, useCallback, useEffect } from 'react';
import type { DetectedFace, KnownFace } from '../src/types';
import { UploadIcon } from '../src/components/icons/Icons';
import { apiService } from '../src/services/api';
import { useDropzone } from 'react-dropzone';
import LiveDetection from '../src/components/LiveDetection';
import AddKnownFace from '../src/components/AddKnownFace';
import KnownFacesVault from '../src/components/KnownFacesVault';

const FaceDetection = () => {
  const [imageSrc, setImageSrc] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [detectedFaces, setDetectedFaces] = useState<DetectedFace[]>([]);
  const [knownFaces, setKnownFaces] = useState<KnownFace[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const imageRef = useRef<HTMLImageElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    try {
      const storedFaces = localStorage.getItem('knownFaces');
      if (storedFaces) {
        setKnownFaces(JSON.parse(storedFaces));
      }
    } catch (e) {
      console.error("Failed to parse known faces from localStorage", e);
    }
  }, []);

  const saveKnownFaces = (faces: KnownFace[]) => {
    setKnownFaces(faces);
    localStorage.setItem('knownFaces', JSON.stringify(faces));
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setDetectedFaces([]);
      setError(null);
      const reader = new FileReader();
      reader.onload = (event) => setImageSrc(event.target?.result as string);
      reader.readAsDataURL(selectedFile);
    }
  };

  const handleDetect = useCallback(async () => {
    if (!file) return;
    setIsLoading(true);
    setError(null);
    setDetectedFaces([]);

    try {
      const formData = new FormData();
      formData.append('image', file);
      
      const response = await apiService.detectFaces(file);
      if (!response.success) {
        throw new Error(response.error);
      }
      
      setDetectedFaces(response.faces?.map((face, index) => ({
        id: `face-${Date.now()}-${index}`,
        box: {
          x: face.location[0],
          y: face.location[1],
          width: face.location[2] - face.location[0],
          height: face.location[3] - face.location[1]
        }
      })) || []);
    } catch (err: any) {
      setError(err.message || 'Échec de la détection des visages. Veuillez réessayer.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [file]);

  const saveFace = (face: DetectedFace) => {
    const name = prompt("Entrez un nom pour ce visage :");
    if (name && imageRef.current && canvasRef.current) {
      const img = imageRef.current;
      const canvas = canvasRef.current;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;

      const { x, y, width, height } = face.box;
      const sx = x * img.naturalWidth;
      const sy = y * img.naturalHeight;
      const sWidth = width * img.naturalWidth;
      const sHeight = height * img.naturalHeight;
      
      canvas.width = sWidth;
      canvas.height = sHeight;
      ctx.drawImage(img, sx, sy, sWidth, sHeight, 0, 0, sWidth, sHeight);
      
      const imageDataUrl = canvas.toDataURL('image/jpeg');
      const newFace: KnownFace = { id: `known-face-${Date.now()}`, name, imageDataUrl };
      
      saveKnownFaces([...knownFaces, newFace]);
      alert("Ce visage a été enregistré dans le stockage local de votre navigateur. Ceci est une simulation et NON un coffre-fort sécurisé.");
    }
  };
  
  const removeFace = (id: string) => {
    if (window.confirm("Êtes-vous sûr de vouloir retirer cette personne du coffre-fort ?")) {
        saveKnownFaces(knownFaces.filter(f => f.id !== id));
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <header className="mb-8">
        <h1 className="text-4xl font-bold text-cyan-400 tracking-tight">Détection de Visages</h1>
        <p className="mt-2 text-slate-400">Détectez et identifiez des visages en direct via la caméra ou dans vos images</p>
      </header>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 bg-slate-900/60 backdrop-blur-xl border border-slate-700 p-6 rounded-2xl shadow-2xl shadow-black/20">
          <div className="flex flex-col items-center space-y-6">
            {!imageSrc && (
                <div className="w-full p-8 border-2 border-dashed border-slate-600 rounded-xl text-center hover:border-cyan-500 transition-colors cursor-pointer bg-slate-800/50">
                    <label htmlFor="file-upload" className="cursor-pointer">
                        <UploadIcon className="mx-auto h-12 w-12 text-slate-400" />
                        <span className="mt-2 block text-sm font-semibold text-slate-200">Télécharger une Image</span>
                        <span className="mt-1 block text-xs text-slate-500">Les images avec des personnes fonctionnent le mieux</span>
                    </label>
                    <input id="file-upload" name="file-upload" type="file" className="sr-only" accept="image/*" onChange={handleFileChange} />
                </div>
            )}
            {imageSrc && (
              <div className="w-full">
                <div className="relative">
                  <img ref={imageRef} src={imageSrc} alt="Upload preview" className="max-w-full h-auto rounded-lg shadow-md" />
                  <canvas ref={canvasRef} className="hidden" />
                  {detectedFaces.map((face) => {
                    if (!imageRef.current) return null;
                    const { x, y, width, height } = face.box;
                    const { width: imgWidth, height: imgHeight } = imageRef.current.getBoundingClientRect();
                    return (
                      <div
                        key={face.id}
                        className="absolute border-2 border-teal-400 bg-teal-400/20 group cursor-pointer rounded-sm"
                        style={{
                          left: `${x * imgWidth}px`,
                          top: `${y * imgHeight}px`,
                          width: `${width * imgWidth}px`,
                          height: `${height * imgHeight}px`,
                        }}
                        onClick={() => saveFace(face)}
                      >
                        <div className="absolute -top-6 left-0 bg-teal-500 text-white text-xs px-2 py-1 rounded-sm opacity-0 group-hover:opacity-100 transition-opacity">
                          Identifier le visage
                        </div>
                      </div>
                    );
                  })}
                </div>
                <div className="mt-4 text-center">
                    <button onClick={() => {setImageSrc(null); setFile(null); setDetectedFaces([]);}} className="text-sm text-slate-400 hover:text-white transition-colors">Choisir une autre image</button>
                </div>
              </div>
            )}
            {file && (
              <button onClick={handleDetect} disabled={isLoading} className="w-full max-w-xs px-6 py-3 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 disabled:bg-cyan-800 disabled:text-slate-400 disabled:cursor-not-allowed transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-cyan-500/20 disabled:scale-100">
                {isLoading ? 'Détection en cours...' : 'Détecter les visages'}
              </button>
            )}
            {error && <p className="mt-4 text-center text-red-400">{error}</p>}
          </div>
        </div>
        <div className="space-y-8">
          <AddKnownFace onFaceAdded={() => {
            // Recharger la liste des visages connus après ajout
            const storedFaces = localStorage.getItem('knownFaces');
            if (storedFaces) {
              setKnownFaces(JSON.parse(storedFaces));
            }
          }} />
          <KnownFacesVault 
            knownFaces={knownFaces}
            onRemoveFace={removeFace}
          />
        </div>
      </div>
    </div>
  );
};

export default FaceDetection;