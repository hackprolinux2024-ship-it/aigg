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