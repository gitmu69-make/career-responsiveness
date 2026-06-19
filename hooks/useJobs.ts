/**
 * Job management hooks
 * Handle job listing, filtering, and application
 */

'use client';

import { useCallback, useState } from 'react';
import { apiClient, PaginatedResponse } from '@/lib/api-client';

export interface Job {
  id: string;
  title: string;
  company_id: string;
  description?: string;
  salary_min?: number;
  salary_max?: number;
  salary_currency: string;
  location?: string;
  job_type: 'full-time' | 'part-time' | 'contract' | 'internship';
  industry?: string;
  source?: string;
  source_url?: string;
  is_active: boolean;
  view_count: number;
  application_count: number;
  created_at: string;
  updated_at: string;
}

export interface JobFilters {
  page?: number;
  per_page?: number;
  search?: string;
  industry?: string;
  location?: string;
  job_type?: string;
  min_salary?: number;
  max_salary?: number;
  sort_by?: 'newest' | 'oldest' | 'salary_asc' | 'salary_desc' | 'views' | 'applications';
}

export function useJobs() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pagination, setPagination] = useState({
    total: 0,
    page: 1,
    per_page: 20,
    pages: 0,
  });

  const fetchJobs = useCallback(async (filters: JobFilters = {}) => {
    try {
      setLoading(true);
      setError(null);

      const response = await apiClient.get<PaginatedResponse<Job>>('/jobs', filters);

      if (response.error) {
        setError(response.error);
        return;
      }

      setJobs(response.data.data);
      setPagination({
        total: response.data.total,
        page: response.data.page,
        per_page: response.data.per_page,
        pages: response.data.pages,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch jobs');
    } finally {
      setLoading(false);
    }
  }, []);

  const getJob = useCallback(async (jobId: string) => {
    try {
      setLoading(true);
      setError(null);

      const response = await apiClient.get(`/jobs/${jobId}`);

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch job');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const searchJobs = useCallback(
    async (query: string, filters?: JobFilters) => {
      return fetchJobs({ ...filters, search: query });
    },
    [fetchJobs]
  );

  const applyForJob = useCallback(async (jobId: string) => {
    try {
      const response = await apiClient.get(`/jobs/${jobId}/apply`);

      if (response.error) {
        throw new Error(response.error);
      }

      return response.data;
    } catch (err) {
      throw err instanceof Error ? err : new Error('Failed to apply for job');
    }
  }, []);

  const getTrendingJobs = useCallback(async (limit: number = 10) => {
    try {
      const response = await apiClient.get('/jobs/trending/top', { limit });

      if (response.error) {
        throw new Error(response.error);
      }

      return response.data;
    } catch (err) {
      throw err instanceof Error ? err : new Error('Failed to fetch trending jobs');
    }
  }, []);

  return {
    jobs,
    loading,
    error,
    pagination,
    fetchJobs,
    getJob,
    searchJobs,
    applyForJob,
    getTrendingJobs,
  };
}

export function useJobDetail(jobId: string) {
  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchJob = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.get(`/jobs/${jobId}`);

      if (response.error) {
        setError(response.error);
        return;
      }

      setJob(response.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch job');
    } finally {
      setLoading(false);
    }
  }, [jobId]);

  return { job, loading, error, fetchJob };
}
