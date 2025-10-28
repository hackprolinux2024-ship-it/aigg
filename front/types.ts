
export enum Page {
  TextTranslation = "Traduction de texte",
  TextToSpeech = "Synthèse vocale",
  SpeechToText = "Reconnaissance vocale",
  TextSummarization = "Résumé de texte",
  ObjectRecognition = "Reconnaissance d'objets",
  FaceDetection = "Détection de visages",
}

export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface DetectedObject {
  label: string;
  box: BoundingBox;
}

export interface DetectedFace {
  id: string;
  box: BoundingBox;
}

export interface KnownFace {
  id: string;
  name: string;
  imageDataUrl: string;
}