import React, { useRef, useState, useCallback } from 'react';
import Webcam from 'react-webcam';
import { XIcon } from './icons/Icons';

interface LiveDetectionProps {
  onCapture: (imageSrc: string) => void;
  isProcessing: boolean;
  recognizedName?: string;
}

const LiveDetection: React.FC<LiveDetectionProps> = ({ onCapture, isProcessing, recognizedName }) => {
  const webcamRef = useRef<Webcam>(null);
  const [isActive, setIsActive] = useState(false);

  const capture = useCallback(() => {
    const imageSrc = webcamRef.current?.getScreenshot();
    if (imageSrc) {
      onCapture(imageSrc);
    }
  }, [onCapture]);

  // Capturer une image toutes les 2 secondes quand la caméra est active
  React.useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isActive && !isProcessing) {
      interval = setInterval(() => {
        capture();
      }, 2000);
    }
    return () => {
      if (interval) {
        clearInterval(interval);
      }
    };
  }, [isActive, isProcessing, capture]);

  if (!isActive) {
    return (
      <button
        onClick={() => setIsActive(true)}
        className="w-full px-4 py-3 bg-cyan-600 text-white font-bold rounded-lg hover:bg-cyan-500 transition-all"
      >
        Activer la détection en direct
      </button>
    );
  }

  return (
    <div className="relative rounded-lg overflow-hidden">
      <Webcam
        audio={false}
        ref={webcamRef}
        screenshotFormat="image/jpeg"
        className="w-full rounded-lg"
        videoConstraints={{
          width: 640,
          height: 480,
          facingMode: "user"
        }}
      />
      
      {recognizedName && (
        <div className="absolute bottom-4 left-4 right-4 bg-teal-500 text-white px-4 py-2 rounded-lg shadow-lg">
          Personne reconnue : {recognizedName}
        </div>
      )}

      <button
        onClick={() => setIsActive(false)}
        className="absolute top-2 right-2 bg-red-500 p-2 rounded-full hover:bg-red-600 transition-colors"
      >
        <XIcon className="w-5 h-5 text-white" />
      </button>
    </div>
  );
};

export default LiveDetection;