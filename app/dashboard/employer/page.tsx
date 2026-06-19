'use client';

import React, { useState } from 'react';
import { useUser } from '../../lib/hooks';

export default function EmployerDashboard() {
  const { data: user, loading: userLoading, logout } = useUser();
  const [postingTitle, setPostingTitle] = useState('');
  const [description, setDescription] = useState('');
  const [location, setLocation] = useState('');
  const [jobType, setJobType] = useState('full-time');

  if (userLoading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  if (!user || user.user_type !== 'employer') {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="text-lg">Please login as employer to view this dashboard</div>
      </div>
    );
  }

  const handleLogout = async () => {
    await logout();
    window.location.href = '/';
  };

  const handlePostJob = (e: React.FormEvent) => {
    e.preventDefault();
    // Call API to post job
    console.log({ postingTitle, description, location, jobType });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Employer Dashboard
              </h1>
              <p className="text-gray-600 mt-1">Manage job postings and find top candidates</p>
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
          {/* Post New Job Form */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Post New Job</h2>

              <form onSubmit={handlePostJob} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Job Title
                  </label>
                  <input
                    type="text"
                    value={postingTitle}
                    onChange={(e) => setPostingTitle(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-emerald-500 focus:border-emerald-500"
                    placeholder="e.g., Senior Python Developer"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Location
                  </label>
                  <input
                    type="text"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-emerald-500 focus:border-emerald-500"
                    placeholder="e.g., Accra, Ghana"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Job Type
                  </label>
                  <select
                    value={jobType}
                    onChange={(e) => setJobType(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-emerald-500 focus:border-emerald-500"
                  >
                    <option value="full-time">Full-time</option>
                    <option value="part-time">Part-time</option>
                    <option value="contract">Contract</option>
                    <option value="internship">Internship</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Description
                  </label>
                  <textarea
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-emerald-500 focus:border-emerald-500 h-32"
                    placeholder="Job description..."
                  />
                </div>

                <button
                  type="submit"
                  className="w-full px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition font-medium"
                >
                  Post Job
                </button>
              </form>
            </div>
          </div>

          {/* Job Postings List */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Your Job Postings</h2>

              <div className="space-y-4">
                {/* Sample job postings - replace with actual data */}
                {[
                  {
                    id: '1',
                    title: 'Senior Python Developer',
                    location: 'Accra, Ghana',
                    type: 'full-time',
                    applications: 12,
                    posted: '2 days ago',
                  },
                  {
                    id: '2',
                    title: 'Frontend React Developer',
                    location: 'Kumasi, Ghana',
                    type: 'full-time',
                    applications: 8,
                    posted: '5 days ago',
                  },
                ].map((job) => (
                  <div key={job.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900">
                          {job.title}
                        </h3>
                        <p className="text-gray-600 text-sm">{job.location}</p>
                      </div>

                      <div className="text-right">
                        <div className="text-2xl font-bold text-emerald-600">
                          {job.applications}
                        </div>
                        <p className="text-sm text-gray-600">Applications</p>
                      </div>
                    </div>

                    <div className="flex gap-2 mb-3">
                      <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs font-medium">
                        {job.type}
                      </span>
                      <span className="px-2 py-1 bg-gray-100 text-gray-800 rounded text-xs">
                        Posted {job.posted}
                      </span>
                    </div>

                    <div className="flex gap-2">
                      <button className="flex-1 px-3 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition text-sm font-medium">
                        View Applications
                      </button>
                      <button className="flex-1 px-3 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 transition text-sm font-medium">
                        Edit
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Stats Section */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mt-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Active Jobs</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">2</div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Total Applications</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">20</div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Profile Views</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">156</div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-gray-600 text-sm uppercase font-semibold">Candidates Matched</div>
            <div className="mt-2">
              <div className="text-3xl font-bold text-gray-900">45</div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
