/**
 * React hooks for Career Intelligence API
 * Simplifies data fetching and state management
 */

'use client';

import { useEffect, useState, useCallback } from 'react';
import { apiClient, User, Job, JobRecommendation, StudentProfile } from './api-client';

interface UseQuery<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  refetch: () => Promise<void>;
}

/**
 * Hook to fetch current user
 */
export function useUser(): UseQuery<User> & { logout: () => Promise<void> } {
  const [data, setData] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refetch = useCallback(async () => {
    try {
      setLoading(true);
      apiClient.loadToken();
      const response = await apiClient.getCurrentUser();
      if (response.error) {
        setError(response.error);
      } else {
        setData(response.data || null);
        setError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch user');
    } finally {
      setLoading(false);
    }
  }, []);

  const logout = useCallback(async () => {
    await apiClient.logout();
    setData(null);
  }, []);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch, logout };
}

/**
 * Hook to fetch jobs with filtering
 */
export function useJobs(
  page: number = 1,
  search?: string,
  location?: string,
  jobType?: string
): UseQuery<{ jobs: Job[]; total: number; pages: number }> {
  const [data, setData] = useState<{ jobs: Job[]; total: number; pages: number } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refetch = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.getJobs(page, 20, search, location, jobType);
      if (response.error) {
        setError(response.error);
      } else {
        setData({
          jobs: response.data?.data || [],
          total: response.data?.total || 0,
          pages: response.data?.pages || 1,
        });
        setError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch jobs');
    } finally {
      setLoading(false);
    }
  }, [page, search, location, jobType]);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch };
}

/**
 * Hook to fetch job recommendations
 */
export function useJobRecommendations(): UseQuery<JobRecommendation[]> {
  const [data, setData] = useState<JobRecommendation[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refetch = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.getJobRecommendations();
      if (response.error) {
        setError(response.error);
      } else {
        setData(response.data || []);
        setError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch recommendations');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch };
}

/**
 * Hook to fetch student profile
 */
export function useStudentProfile(): UseQuery<StudentProfile> {
  const [data, setData] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refetch = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.getStudentProfile();
      if (response.error) {
        setError(response.error);
      } else {
        setData(response.data || null);
        setError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch profile');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch };
}

/**
 * Hook for career roadmap
 */
export function useCareerRoadmap() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refetch = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.getCareerRoadmap();
      if (response.error) {
        setError(response.error);
      } else {
        setData(response.data || null);
        setError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch roadmap');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch };
}
