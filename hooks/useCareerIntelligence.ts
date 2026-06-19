/**
 * useCareerIntelligence - Main hook combining all features
 * Provides complete access to Career Intelligence platform
 */

'use client';

import { useAuth } from './useAuth';
import { useJobs, type JobFilters } from './useJobs';
import { useAnalysis } from './useAnalysis';
import { useRecommendations } from './useAnalysis';

/**
 * Main hook for Career Intelligence Platform
 * Combines auth, jobs, analysis, and recommendations
 */
export function useCareerIntelligence() {
  const auth = useAuth();
  const jobs = useJobs();
  const analysis = useAnalysis();
  const recommendations = useRecommendations();

  return {
    // Auth
    auth: {
      user: auth.user,
      isAuthenticated: auth.isAuthenticated,
      loading: auth.loading,
      login: auth.login,
      register: auth.register,
      logout: auth.logout,
    },

    // Jobs
    jobs: {
      list: jobs.jobs,
      fetchJobs: jobs.fetchJobs,
      getJob: jobs.getJob,
      searchJobs: jobs.searchJobs,
      applyForJob: jobs.applyForJob,
      getTrendingJobs: jobs.getTrendingJobs,
      loading: jobs.loading,
      error: jobs.error,
      pagination: jobs.pagination,
    },

    // Analysis
    analysis: {
      analyzeProfile: analysis.analyzeProfile,
      getEmployability: analysis.getEmployability,
      getSkillGaps: analysis.getSkillGaps,
      getCareerPath: analysis.getCareerPath,
      compareJobs: analysis.compareJobs,
      loading: analysis.loading,
      error: analysis.error,
    },

    // Recommendations
    recommendations: {
      getJobRecommendations: recommendations.getJobRecommendations,
      getLearningPath: recommendations.getLearningPath,
      getCertifications: recommendations.getCertifications,
      getProjects: recommendations.getProjects,
      getCareerRoadmap: recommendations.getCareerRoadmap,
      getNextSteps: recommendations.getNextSteps,
      loading: recommendations.loading,
      error: recommendations.error,
    },
  };
}

// Export individual hooks for modularity
export { useAuth } from './useAuth';
export { useJobs } from './useJobs';
export { useAnalysis, useRecommendations } from './useAnalysis';
