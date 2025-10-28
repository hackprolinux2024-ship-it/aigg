import React, { useRef, useCallback, useState, useEffect } from 'react';
import Webcam from 'react-webcam';

interface Props {
  onCapture?: (imageSrc: string) => void;
}

const LiveDetection: React.FC<Props> = ({ onCapture }) => {
  const webcamRef = useRef<Webcam>(null);
  const intervalRef = useRef<NodeJS.Timeout>();
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Configuration de la webcam
  const videoConstraints = {
    width: 1280,
    height: 720,
    facingMode: "user",
    audio: false,
  };

  // Vérifier les permissions au démarrage
  useEffect(() => {
    async function checkPermissions() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        setHasPermission(true);
        stream.getTracks().forEach(track => track.stop()); // Libérer la caméra
      } catch (err) {
        setHasPermission(false);
        setError('Accès à la caméra refusé. Veuillez autoriser l\'accès dans les paramètres de votre navigateur.');
      }
    }
    checkPermissions();
  }, []);

  const handleStartCapture = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }

    intervalRef.current = setInterval(() => {
      const imageSrc = webcamRef.current?.getScreenshot();
      if (imageSrc && onCapture) {
        onCapture(imageSrc);
      }
    }, 1000); // Capture every second
  }, [onCapture]);

  const handleStopCapture = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = undefined;
    }
  }, []);

  return (
    <div className="space-y-4">
      {error ? (
        <div className="p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg">
          {error}
        </div>
      ) : (
        <Webcam
          ref={webcamRef}
          audio={false}
          screenshotFormat="image/jpeg"
          className="w-full rounded-lg shadow-lg"
          mirrored
          imageSmoothing
          forceScreenshotSourceSize
          disablePictureInPicture
          videoConstraints={videoConstraints}
          onUserMedia={() => setError(null)}
          onUserMediaError={(err) => {
            console.error('Erreur webcam:', err);
            setError('Impossible d\'accéder à la caméra. Veuillez vérifier les permissions.');
          }}
          screenshotQuality={0.92}
        />
      )}
      <div className="flex space-x-4">
        <button
          onClick={handleStartCapture}
          className="flex-1 px-4 py-2 bg-green-600 text-white font-medium rounded-lg hover:bg-green-500 transition-colors"
        >
          Démarrer la détection
        </button>
        <button
          onClick={handleStopCapture}
          className="flex-1 px-4 py-2 bg-red-600 text-white font-medium rounded-lg hover:bg-red-500 transition-colors"
        >
          Arrêter
        </button>
      </div>
    </div>
  );
};

export default LiveDetection;