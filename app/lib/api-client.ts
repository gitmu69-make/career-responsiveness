/**
 * Career Intelligence API Client
 * Handles all communication with FastAPI backend
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

interface AuthToken {
  access_token: string;
  token_type: string;
}

interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  user_type: 'student' | 'employer' | 'admin';
  is_active: boolean;
  created_at: string;
}

interface Job {
  id: string;
  title: string;
  company_id: string;
  description: string;
  location: string;
  job_type: string;
  industry: string;
  salary_min?: number;
  salary_max?: number;
  salary_currency?: string;
  source: string;
  is_active: boolean;
  created_at: string;
  required_skills?: Skill[];
  preferred_skills?: Skill[];
}

interface Skill {
  id: string;
  name: string;
  category: string;
  proficiency_level?: string;
}

interface JobRecommendation {
  job_id: string;
  job_title: string;
  company_id: string;
  industry: string;
  location: string;
  employability_score: number;
  matched_skills: string[];
  missing_skills: string[];
  match_reason: string;
}

interface StudentProfile {
  id: string;
  user_id: string;
  skills: Skill[];
  education_level: string;
  experience_years: number;
  interest_areas: string[];
}

interface EmployabilityAnalysis {
  analysis_id: string;
  job_id: string;
  overall_score: number;
  score_breakdown: {
    required_skills_match: number;
    required_skills_total: number;
    education_match: number;
    experience_match: number;
  };
  matched_skills: string[];
  missing_skills: string[];
}

class CareerIntelligenceAPI {
  private token: string | null = null;

  /**
   * Initialize with authentication token (from localStorage)
   */
  loadToken() {
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('auth_token');
    }
  }

  /**
   * Generic request handler
   */
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const url = `${API_BASE_URL}${endpoint}`;
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`;
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (!response.ok) {
        const error = await response.json();
        return {
          error: error.detail || error.message || 'Request failed',
        };
      }

      const data = await response.json();
      return { data };
    } catch (error) {
      return {
        error: error instanceof Error ? error.message : 'Network error',
      };
    }
  }

  /**
   * Authentication
   */

  async register(
    email: string,
    password: string,
    firstName: string,
    lastName: string,
    userType: 'student' | 'employer'
  ): Promise<ApiResponse<AuthToken>> {
    return this.request<AuthToken>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        email,
        password,
        first_name: firstName,
        last_name: lastName,
        user_type: userType,
      }),
    });
  }

  async login(email: string, password: string): Promise<ApiResponse<AuthToken>> {
    const response = await this.request<AuthToken>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    if (response.data?.access_token) {
      this.token = response.data.access_token;
      if (typeof window !== 'undefined') {
        localStorage.setItem('auth_token', response.data.access_token);
      }
    }

    return response;
  }

  async logout(): Promise<void> {
    this.token = null;
    if (typeof window !== 'undefined') {
      localStorage.removeItem('auth_token');
    }
  }

  async getCurrentUser(): Promise<ApiResponse<User>> {
    return this.request<User>('/auth/me');
  }

  /**
   * Jobs
   */

  async getJobs(
    page: number = 1,
    limit: number = 20,
    search?: string,
    location?: string,
    jobType?: string
  ): Promise<ApiResponse<{ data: Job[]; total: number; pages: number }>> {
    const params = new URLSearchParams({
      page: page.toString(),
      limit: limit.toString(),
    });

    if (search) params.append('search', search);
    if (location) params.append('location', location);
    if (jobType) params.append('job_type', jobType);

    return this.request(`/jobs?${params.toString()}`);
  }

  async getJobById(jobId: string): Promise<ApiResponse<Job>> {
    return this.request(`/jobs/${jobId}`);
  }

  async searchJobs(query: string, limit: number = 20): Promise<ApiResponse<Job[]>> {
    return this.request(`/jobs?search=${encodeURIComponent(query)}&limit=${limit}`);
  }

  /**
   * Skills
   */

  async getSkills(
    category?: string,
    limit: number = 50
  ): Promise<ApiResponse<Skill[]>> {
    const params = new URLSearchParams({ limit: limit.toString() });
    if (category) params.append('category', category);

    return this.request(`/skills?${params.toString()}`);
  }

  async getSkillDemandTrends(): Promise<ApiResponse<any>> {
    return this.request('/skills/demand/trends');
  }

  async getSkillSalaryAnalysis(): Promise<ApiResponse<any>> {
    return this.request('/skills/salary/analysis');
  }

  /**
   * Analysis
   */

  async analyzeProfileVsJob(jobId: string): Promise<ApiResponse<EmployabilityAnalysis>> {
    return this.request(`/analysis/profile/${jobId}`, {
      method: 'POST',
    });
  }

  async getEmployabilitySummary(): Promise<ApiResponse<any>> {
    return this.request('/analysis/employability');
  }

  async getSkillGaps(jobId: string): Promise<ApiResponse<any>> {
    return this.request(`/analysis/skill-gaps/${jobId}`);
  }

  /**
   * Recommendations
   */

  async getJobRecommendations(
    limit: number = 10
  ): Promise<ApiResponse<JobRecommendation[]>> {
    return this.request(`/recommendations/jobs?limit=${limit}`);
  }

  async getCareerPath(jobId: string): Promise<ApiResponse<any>> {
    return this.request(`/recommendations/learning-path/${jobId}`);
  }

  async getCertificationRecommendations(): Promise<ApiResponse<any>> {
    return this.request('/recommendations/certifications');
  }

  async getProjectIdeas(): Promise<ApiResponse<any>> {
    return this.request('/recommendations/projects');
  }

  async getCareerRoadmap(): Promise<ApiResponse<any>> {
    return this.request('/recommendations/career-roadmap');
  }

  async getNextSteps(jobId: string): Promise<ApiResponse<any>> {
    return this.request(`/recommendations/next-steps/${jobId}`);
  }

  /**
   * Student Profile
   */

  async getStudentProfile(): Promise<ApiResponse<StudentProfile>> {
    return this.request('/students');
  }

  async updateStudentProfile(data: Partial<StudentProfile>): Promise<ApiResponse<StudentProfile>> {
    return this.request('/students', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async addStudentSkill(skill: Skill): Promise<ApiResponse<StudentProfile>> {
    return this.request('/students/skills', {
      method: 'POST',
      body: JSON.stringify(skill),
    });
  }
}

export const apiClient = new CareerIntelligenceAPI();
export type {
  User,
  Job,
  Skill,
  JobRecommendation,
  StudentProfile,
  EmployabilityAnalysis,
  AuthToken,
};
