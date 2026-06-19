/**
 * Authentication hooks
 * Handle login, registration, logout, and token management
 */

'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiClient, tokenManager } from '@/lib/api-client';

export interface User {
  id: string;
  email: string;
  first_name?: string;
  last_name?: string;
  user_type: 'student' | 'employer' | 'educator' | 'admin';
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface AuthContextType {
  user: User | null;
  loading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  register: (data: RegisterData) => Promise<boolean>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

export interface RegisterData {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
  user_type: 'student' | 'employer' | 'educator';
}

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  // Initialize auth from localStorage
  useEffect(() => {
    const initAuth = async () => {
      try {
        const savedUser = localStorage.getItem('user');
        const token = tokenManager.getAccessToken();

        if (savedUser && token) {
          setUser(JSON.parse(savedUser));
          setIsAuthenticated(true);
        }
      } finally {
        setLoading(false);
      }
    };

    initAuth();
  }, []);

  const login = useCallback(
    async (email: string, password: string): Promise<boolean> => {
      try {
        setLoading(true);

        const response = await apiClient.post('/auth/login', {
          email,
          password,
        });

        if (response.error) {
          console.error('Login failed:', response.error);
          return false;
        }

        const { access_token, refresh_token, user: userData } = response.data;

        tokenManager.setAccessToken(access_token);
        tokenManager.setRefreshToken(refresh_token);
        localStorage.setItem('user', JSON.stringify(userData));

        setUser(userData);
        setIsAuthenticated(true);

        return true;
      } catch (error) {
        console.error('Login error:', error);
        return false;
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const register = useCallback(
    async (data: RegisterData): Promise<boolean> => {
      try {
        setLoading(true);

        const response = await apiClient.post('/auth/register', data);

        if (response.error) {
          console.error('Registration failed:', response.error);
          return false;
        }

        const { access_token, refresh_token, user: userData } = response.data;

        tokenManager.setAccessToken(access_token);
        tokenManager.setRefreshToken(refresh_token);
        localStorage.setItem('user', JSON.stringify(userData));

        setUser(userData);
        setIsAuthenticated(true);

        return true;
      } catch (error) {
        console.error('Registration error:', error);
        return false;
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const logout = useCallback(() => {
    tokenManager.clearTokens();
    setUser(null);
    setIsAuthenticated(false);
  }, []);

  const refreshUser = useCallback(async () => {
    try {
      const response = await apiClient.get('/auth/me');

      if (!response.error && response.data) {
        setUser(response.data);
        localStorage.setItem('user', JSON.stringify(response.data));
      } else {
        logout();
      }
    } catch (error) {
      console.error('Refresh user error:', error);
      logout();
    }
  }, [logout]);

  return {
    user,
    loading,
    isAuthenticated,
    login,
    register,
    logout,
    refreshUser,
  };
}
