import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

export interface VaultEntry {
  id: number;
  title: string;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface VaultAuthResponse {
  success: boolean;
  authenticated?: boolean;
  token?: string;
  error?: string;
}

class VaultService {
  private getAuthHeader() {
    const token = localStorage.getItem('vault_token');
    return {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    };
  }

  async authenticate(imageBlob: Blob): Promise<VaultAuthResponse> {
    const formData = new FormData();
    formData.append('face_image', imageBlob, 'face.jpg');

    try {
      const response = await axios.post(
        `${API_URL}/vault/authenticate/`, 
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      if (response.data.authenticated) {
        const token = response.data.token;
        localStorage.setItem('vault_token', token);
        return {
          success: true,
          authenticated: true,
          token
        };
      }
      
      return {
        success: false,
        authenticated: false,
        error: 'Authentication failed'
      };
    } catch (error: any) {
      return {
        success: false,
        authenticated: false,
        error: error.response?.data?.error || 'Error during authentication'
      };
    }
  }

  async checkAuth(): Promise<boolean> {
    try {
      const response = await axios.get(
        `${API_URL}/vault/check-auth/`,
        this.getAuthHeader()
      );
      return response.data.authenticated;
    } catch (error) {
      return false;
    }
  }

  async logout(): Promise<void> {
    localStorage.removeItem('vault_token');
  }

  async getEntries(): Promise<VaultEntry[]> {
    try {
      const response = await axios.get(
        `${API_URL}/vault/entries/`,
        this.getAuthHeader()
      );
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch vault entries');
    }
  }

  async getEntry(id: number): Promise<VaultEntry> {
    try {
      const response = await axios.get(
        `${API_URL}/vault/entries/${id}/`,
        this.getAuthHeader()
      );
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch vault entry');
    }
  }

  async createEntry(data: { title: string; content: string }): Promise<VaultEntry> {
    try {
      const response = await axios.post(
        `${API_URL}/vault/entries/`,
        data,
        this.getAuthHeader()
      );
      return response.data;
    } catch (error) {
      throw new Error('Failed to create vault entry');
    }
  }

  async updateEntry(id: number, data: Partial<VaultEntry>): Promise<VaultEntry> {
    try {
      const response = await axios.put(
        `${API_URL}/vault/entries/${id}/`,
        data,
        this.getAuthHeader()
      );
      return response.data;
    } catch (error) {
      throw new Error('Failed to update vault entry');
    }
  }

  async deleteEntry(id: number): Promise<void> {
    try {
      await axios.delete(
        `${API_URL}/vault/entries/${id}/`,
        this.getAuthHeader()
      );
    } catch (error) {
      throw new Error('Failed to delete vault entry');
    }
  }
}

export const vaultService = new VaultService();