'use client';

import React, { useState } from 'react';
import { useUser, useJobRecommendations, useStudentProfile } from '../../lib/hooks';

export default function StudentDashboard() {
  const { data: user, loading: userLoading, logout } = useUser();
  const { data: recommendations, loading: recommendationsLoading } = useJobRecommendations();
  const { data: profile, loading: profileLoading } = useStudentProfile();

  if (userLoading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="text-lg">Please login to view your dashboard</div>
      </div>
    );
  }

  const handleLogout = async () => {
    await logout();
    window.location.href = '/';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Welcome, {user.first_name}!
              </h1>
              <p className="text-gray-600 mt-1">Student Dashboard</p>
            </div>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Profile Summary */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Profile</h2>

              {profileLoading ? (
                <div className="text-gray-500">Loading profile...</div>
              ) : profile ? (
                <div className="space-y-4">
                  <div>
                    <p className="text-sm text-gray-600">Email</p>
                    <p className="text-lg font-medium text-gray-900">{user.email}</p>
                  </div>

                  {profile.education_level && (
                    <div>
                      <p className="text-sm text-gray-600">Education Level</p>
                      <p className="text-lg font-medium text-gray-900">
                        {profile.education_level}
                      </p>
                    </div>
                  )}

                  {profile.experience_years !== undefined && (
                    <div>
                      <p className="text-sm text-gray-600">Experience</p>
                      <p className="text-lg font-medium text-gray-900">
                        {profile.experience_years} years
                      </p>
                    </div>
                  )}

                  {profile.skills && profile.skills.length > 0 && (
                    <div>
                      <p className="text-sm text-gray-600 mb-2">Skills</p>
                      <div className="flex flex-wrap gap-2">
                        {profile.skills.slice(0, 5).map((skill) => (
                          <span
                            key={skill.id}
                            className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                          >
                            {skill.name}
                          </span>
                        ))}
                        {profile.skills.length > 5 && (
                          <span className="px-3 py-1 bg-gray-100 text-gray-800 rounded-full text-sm">
                            +{profile.skills.length - 5} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  <button className="w-full mt-6 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition">
                    Edit Profile
                  </button>
                </div>
              ) : (
                <div className="text-gray-500">No profile data</div>
              )}
            </div>
          </div>

          {/* Recommendations */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Job Recommendations</h2>

              {recommendationsLoading ? (
                <div className="text-gray-500">Loading recommendations...</div>
              ) : recommendations && recommendations.length > 0 ? (
                <div className="space-y-4">
                  {recommendations.map((job) => (
                    <div key={job.job_id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition">
                      <div className="flex justify-between items-start mb-2">
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900">
                            {job.job_title}
                          </h3>
                          <p className="text-gray-600 text-sm">{job.location}</p>
                        </div>

                        <div className="text-right">
                          <div className="text-3xl font-bold text-indigo-600">
                            {Math.round(job.employability_score)}%
                          </div>
                          <p className="text-sm text-gray-600">Match</p>
                        </div>
                      </div>

                      <p className="text-gray-700 text-sm mb-3">{job.match_reason}</p>

                      <div className="grid grid-cols-2 gap-4 mb-3">
                        <div>
                          <p className="text-xs text-gray-600 uppercase font-semibold mb-1">
                            Matched Skills
                          </p>
                          <div className="flex flex-wrap gap-1">
                            {job.matched_skills.slice(0, 3).map((skill) => (
                              <span
                                key={skill}
                                className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs"
                              >
                                {skill}
                              </span>
                            ))}
                          </div>
                        </div>

                        <div>
                          <p className="text-xs text-gray-600 uppercase font-semibold mb-1">
                            Missing Skills
                          </p>
                          <div className="flex flex-wrap gap-1">
                            {job.missing_skills.slice(0, 3).map((skill) => (
                              <span
                                key={skill}
                                className="px-2 py-1 bg-red-100 text-red-800 rounded text-xs"
                              >
                                {skill}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>

                      <button className="w-full px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition text-sm font-medium">
                        View Details & Learning Path
                      </button>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-gray-500">No recommendations yet. Complete your profile to get personalized job matches.</div>
              )}
            </div>
          </div>
        </div>

        {/* Stats Section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Profile Completion</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">
                {profile ? '75%' : '0%'}
              </div>
              <div className="mt-2 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-indigo-600 h-2 rounded-full"
                  style={{ width: profile ? '75%' : '0%' }}
                />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Skills Added</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">
                {profile?.skills?.length || 0}
              </div>
              <p className="text-gray-600 text-sm mt-1">Keep adding skills to improve matches</p>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Job Matches</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">
                {recommendations?.length || 0}
              </div>
              <p className="text-gray-600 text-sm mt-1">Personalized recommendations</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
