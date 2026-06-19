/**
 * Career analysis and recommendations hooks
 * Handle employability scoring, learning paths, and recommendations
 */

'use client';

import { useCallback, useState } from 'react';
import { apiClient } from '@/lib/api-client';

export interface EmployabilityScore {
  id: string;
  student_id: string;
  job_id: string;
  overall_score: number;
  matched_skills_count: number;
  missing_skills_count: number;
  gap_analysis?: {
    required_skills: string[];
    matched_skills: string[];
    missing_skills: string[];
  };
  recommendations?: string[];
  created_at: string;
}

export interface LearningPath {
  id: string;
  student_id: string;
  target_job_id?: string;
  goal: string;
  description?: string;
  status: 'not_started' | 'in_progress' | 'completed';
  progress_percentage: number;
  estimated_weeks?: number;
  difficulty_level?: string;
  projects?: any[];
  certifications?: string[];
  courses?: string[];
  skills_to_acquire?: string[];
  created_at: string;
  updated_at: string;
}

export function useAnalysis() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyzeProfile = useCallback(async (jobId: string) => {
    try {
      setLoading(true);
      setError(null);

      const response = await apiClient.post(`/analysis/profile/${jobId}`, {});

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to analyze profile';
      setError(message);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const getEmployability = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.get('/analysis/employability');

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch employability');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const getSkillGaps = useCallback(async (jobId: string) => {
    try {
      setLoading(true);
      const response = await apiClient.get(`/analysis/skill-gaps/${jobId}`);

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch skill gaps');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const getCareerPath = useCallback(async (jobId: string) => {
    try {
      setLoading(true);
      const response = await apiClient.get(`/analysis/career-path/${jobId}`);

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch career path');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const compareJobs = useCallback(async (jobIds: string[]) => {
    try {
      setLoading(true);

      // Build query string
      const params = jobIds.reduce((acc, id) => {
        acc.append('job_ids', id);
        return acc;
      }, new URLSearchParams());

      const response = await apiClient.get(`/analysis/compare-jobs?${params}`);

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to compare jobs');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    loading,
    error,
    analyzeProfile,
    getEmployability,
    getSkillGaps,
    getCareerPath,
    compareJobs,
  };
}

export function useRecommendations() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getJobRecommendations = useCallback(async (limit: number = 10, minScore: number = 50) => {
    try {
      setLoading(true);
      const response = await apiClient.get('/recommendations/jobs', {
        limit,
        min_score: minScore,
      });

      if (response.error) {
        setError(response.error);
        return [];
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch recommendations');
      return [];
    } finally {
      setLoading(false);
    }
  }, []);

  const getLearningPath = useCallback(async (jobId: string): Promise<LearningPath | null> => {
    try {
      setLoading(true);
      const response = await apiClient.get<LearningPath>(`/recommendations/learning-path/${jobId}`);

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch learning path');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const getCertifications = useCallback(async (limit: number = 5) => {
    try {
      setLoading(true);
      const response = await apiClient.get('/recommendations/certifications', { limit });

      if (response.error) {
        setError(response.error);
        return [];
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch certifications');
      return [];
    } finally {
      setLoading(false);
    }
  }, []);

  const getProjects = useCallback(
    async (jobId?: string, difficulty: string = 'intermediate') => {
      try {
        setLoading(true);

        let endpoint = '/recommendations/projects';
        const params: Record<string, any> = { difficulty };

        if (jobId) {
          params.job_id = jobId;
        }

        const response = await apiClient.get(endpoint, params);

        if (response.error) {
          setError(response.error);
          return null;
        }

        return response.data;
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch projects');
        return null;
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const getCareerRoadmap = useCallback(async () => {
    try {
      setLoading(true);
      const response = await apiClient.get('/recommendations/career-roadmap');

      if (response.error) {
        setError(response.error);
        return null;
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch career roadmap');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const getNextSteps = useCallback(async (jobId: string) => {
    try {
      setLoading(true);
      const response = await apiClient.get(`/recommendations/next-steps/${jobId}`);

      if (response.error) {
        setError(response.error);
        return [];
      }

      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch next steps');
      return [];
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    loading,
    error,
    getJobRecommendations,
    getLearningPath,
    getCertifications,
    getProjects,
    getCareerRoadmap,
    getNextSteps,
  };
}
