import axios from 'axios';

const BASE_URL = 'http://localhost:8000/api';  // Adjust this according to your backend URL

export const apiService = {
  async detectFaces(image: File) {
    const formData = new FormData();
    formData.append('image', image);
    
    try {
      const response = await axios.post(`${BASE_URL}/visage/detect/`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      return {
        success: true,
        faces: response.data.faces,
      };
    } catch (error) {
      return {
        success: false,
        error: 'Failed to detect faces',
      };
    }
  },

  async transcribeAudio(formData: FormData) {
    try {
      const response = await axios.post(`${BASE_URL}/stt/transcribe/`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      return {
        success: true,
        text: response.data.text,
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.error || 'Erreur lors de la transcription',
      };
    }
  },
};