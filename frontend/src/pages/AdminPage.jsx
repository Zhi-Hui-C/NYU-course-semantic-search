import { useState, useEffect, useRef } from 'react';
import {
  triggerScrape,
  getScrapeStatus,
  triggerEmbed,
  getEmbedStatus,
  getCourseCount,
} from '../api';

import { Settings, Play, Loader2, CheckCircle2, AlertCircle, Database, Brain } from 'lucide-react';


export default function AdminPage() {
  const [scrapeState, setScrapeState] = useState({ status: 'idle', message: '', details: {} });
  const [embedState, setEmbedState] = useState({ status: 'idle', message: '', details: {} });
  const [courseCount, setCourseCount] = useState({ total: 0, embedded: 0 });

  useEffect(() => {
    // Load initial status
    getScrapeStatus().then((r) => setScrapeState(r.data)).catch(() => {});
    getEmbedStatus().then((r) => setEmbedState(r.data)).catch(() => {});
    getCourseCount().then((r) => setCourseCount(r.data)).catch(() => {});
  }, [user]);

  // Poll for status updates
  useEffect(() => {
    if (scrapeState.status === 'running' || embedState.status === 'running') {
      const interval = setInterval(async () => {
        try {
          const [sr, er, cr] = await Promise.all([
            getScrapeStatus(),
            getEmbedStatus(),
            getCourseCount(),
          ]);
          setScrapeState(sr.data);
          setEmbedState(er.data);
          setCourseCount(cr.data);
        } catch {}
      }, 3000);
      return () => clearInterval(interval);
    }
  }, [scrapeState.status, embedState.status]);

  const handleScrape = async () => {
    try {
      const res = await triggerScrape();
      setScrapeState(res.data);
    } catch (err) {
      console.error('Scrape trigger failed:', err);
    }
  };

  const handleEmbed = async () => {
    try {
      const res = await triggerEmbed();
      setEmbedState(res.data);
    } catch (err) {
      console.error('Embed trigger failed:', err);
    }
  };

  const StatusIcon = ({ status }) => {
    if (status === 'running') return <Loader2 className="w-5 h-5 animate-spin text-blue-500" />;
    if (status === 'completed') return <CheckCircle2 className="w-5 h-5 text-green-500" />;
    if (status === 'started') return <Loader2 className="w-5 h-5 animate-spin text-blue-500" />;
    return <AlertCircle className="w-5 h-5 text-gray-400" />;
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-6">
        <Settings className="w-7 h-7 text-violet-600" />
        <h1 className="text-2xl font-bold text-gray-900">Admin Panel</h1>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 gap-4 mb-8">
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <div className="flex items-center gap-2 text-gray-500 text-sm mb-1">
            <Database className="w-4 h-4" />
            Total Courses
          </div>
          <p className="text-3xl font-bold text-gray-900">{courseCount.total}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <div className="flex items-center gap-2 text-gray-500 text-sm mb-1">
            <Brain className="w-4 h-4" />
            Embedded
          </div>
          <p className="text-3xl font-bold text-gray-900">{courseCount.embedded}</p>
        </div>
      </div>

      {/* Scrape Card */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 mb-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Database className="w-5 h-5 text-blue-600" />
              Scrape Courses
            </h2>
            <p className="text-sm text-gray-500 mt-1">
              Fetch all courses from the NYU bulletin website
            </p>
          </div>
          <button
            onClick={handleScrape}
            disabled={scrapeState.status === 'running' || scrapeState.status === 'started'}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 text-white text-sm font-semibold hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {scrapeState.status === 'running' || scrapeState.status === 'started' ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Play className="w-4 h-4" />
            )}
            {scrapeState.status === 'running' || scrapeState.status === 'started' ? 'Running...' : 'Start Scrape'}
          </button>
        </div>
        <div className="mt-4 flex items-center gap-2 text-sm">
          <StatusIcon status={scrapeState.status} />
          <span className="text-gray-600">{scrapeState.message}</span>
        </div>
        {scrapeState.details && scrapeState.details.total_courses != null && (
          <div className="mt-2 text-xs text-gray-500">
            Scraped {scrapeState.details.total_courses} courses from {scrapeState.details.total_departments} departments
            {scrapeState.details.errors?.length > 0 && (
              <span className="text-red-500 ml-2">({scrapeState.details.errors.length} errors)</span>
            )}
          </div>
        )}
      </div>

      {/* Embed Card */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Brain className="w-5 h-5 text-purple-600" />
              Generate Embeddings
            </h2>
            <p className="text-sm text-gray-500 mt-1">
              Embed courses with Nomic model for semantic search
            </p>
          </div>
          <button
            onClick={handleEmbed}
            disabled={embedState.status === 'running' || embedState.status === 'started' || courseCount.total === 0}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-purple-600 text-white text-sm font-semibold hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {embedState.status === 'running' || embedState.status === 'started' ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Play className="w-4 h-4" />
            )}
            {embedState.status === 'running' || embedState.status === 'started' ? 'Running...' : 'Start Embedding'}
          </button>
        </div>
        <div className="mt-4 flex items-center gap-2 text-sm">
          <StatusIcon status={embedState.status} />
          <span className="text-gray-600">{embedState.message}</span>
        </div>
        {embedState.details && embedState.details.total != null && (
          <div className="mt-2 text-xs text-gray-500">
            Embedded {embedState.details.embedded} / {embedState.details.total} courses
          </div>
        )}
      </div>
    </div>
  );
}
