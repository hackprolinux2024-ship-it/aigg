export interface DetectedFace {
  id: string;
  box: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
}

export interface KnownFace {
  id: string;
  name: string;
  imageDataUrl: string;
}

export interface FaceDetectionResponse {
  success: boolean;
  faces: Array<{
    location: {
      top: number;
      right: number;
      bottom: number;
      left: number;
    };
    confidence: number;
  }>;
  matched_faces?: Array<{
    name: string;
    confidence: number;
  }>;
  annotated_image?: string;
  error?: string;
}