import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface ObjectDetectionResponse {
  success: boolean;
  detections?: Array<{
    label: string;
    confidence: number;
    bbox: [number, number, number, number];
  }>;
  error?: string;
}

export interface TextToSpeechResponse {
  audio_url: string;
  text: string;
  language: string;
  error?: string;
}

export interface SpeechToTextResponse {
  success: boolean;
  text?: string;
  error?: string;
}

export interface TranslationResponse {
  success: boolean;
  translated_text?: string;
  error?: string;
}

export interface TextSummaryResponse {
  success: boolean;
  summary?: string;
  original_text?: string;
  reduction_ratio?: number;
  error?: string;
}

export interface DocumentSummaryResponse {
  success: boolean;
  summary?: string;
  error?: string;
}

import type { FaceDetectionResponse } from '../types';// API Service
export const apiService = {
  // Object Detection
  detectObjects: async (image: File): Promise<ObjectDetectionResponse> => {
    const formData = new FormData();
    formData.append('image', image);

    try {
      const response = await api.post('/vision/detect-objects/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error: any) {
      return {
        success: false,
        detections: [],
        error: error.response?.data?.error || 'Erreur lors de la détection des objets',
      };
    }
  },

  // Face Detection
  detectFaces: async (image: File): Promise<FaceDetectionResponse> => {
    const formData = new FormData();
    formData.append('image', image);

    try {
      const response = await api.post('/visage/detect/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.error || 'Erreur lors de la détection des visages',
      };
    }
  },

  // Text to Speech
  textToSpeech: async (text: string, language: string = 'fr'): Promise<TextToSpeechResponse> => {
    try {
      const response = await api.post('/tts/convert/', { text, language });
      return response.data;
    } catch (error: any) {
      return {
        audio_url: '',
        text: '',
        language: '',
        error: error.response?.data?.error || 'Erreur lors de la conversion en audio',
      };
    }
  },

  // Speech to Text
  speechToText: async (audioBlob: Blob, language: string = 'fr'): Promise<SpeechToTextResponse> => {
    const formData = new FormData();
    formData.append('audio', audioBlob);
    formData.append('language', language);

    try {
      const response = await api.post('/stt/transcribe/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.error || 'Erreur lors de la transcription',
      };
    }
  },

  // Translation
  translateText: async (
    text: string,
    sourceLang: string = 'fr',
    targetLang: string = 'en'
  ): Promise<TranslationResponse> => {
    try {
      const response = await api.post('/translation/translate/', {
        text,
        source_lang: sourceLang,
        target_lang: targetLang,
      });
      return response.data;
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.error || 'Erreur lors de la traduction',
      };
    }
  },

  // Document Summary
  summarizeDocument: async (document: File): Promise<DocumentSummaryResponse> => {
    const formData = new FormData();
    formData.append('document', document);

    try {
      const response = await api.post('/resume/summarize/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.error || 'Erreur lors de la génération du résumé',
      };
    }
  },

  // Text Summary
  summarizeText: async (text: string): Promise<TextSummaryResponse> => {
    try {
      const response = await api.post('/resume/summarize/', { text });
      if (!response.data.error) {
        return {
          success: true,
          summary: response.data.summary,
          original_text: text,
          reduction_ratio: response.data.summary_length / response.data.original_length
        };
      } else {
        throw new Error(response.data.error);
      }
    } catch (error: any) {
      return {
        success: false,
        summary: '',
        original_text: text,
        reduction_ratio: 0,
        error: error.response?.data?.error || error.message || 'Erreur lors de la génération du résumé'
      };
    }
  },

  // Add Known Face
  addKnownFace: async (formData: FormData): Promise<{ success: boolean; message?: string; error?: string }> => {
    try {
      const response = await api.post('/visage/add-known-face/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return {
        success: true,
        message: 'Visage ajouté avec succès',
        ...response.data
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.error || 'Erreur lors de l\'ajout du visage',
      };
    }
  },
};