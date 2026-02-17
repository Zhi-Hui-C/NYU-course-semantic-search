import { useState } from 'react';
import { Search, Loader2 } from 'lucide-react';
import { searchCourses, voteCourse, saveCourse, unsaveCourse, getCourseDetails } from '../api';
import { useAuth } from '../AuthContext';
import CourseCard from '../components/CourseCard';
import CourseDetailModal from '../components/CourseDetailModal';

export default function SearchPage() {
  const { user } = useAuth();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  // Detail modal state
  const [detailCourse, setDetailCourse] = useState(null);
  const [detailData, setDetailData] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setSearched(true);
    try {
      const res = await searchCourses(query.trim());
      setResults(res.data.results);
    } catch (err) {
      console.error('Search failed:', err);
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleVote = async (courseId) => {
    try {
      await voteCourse(courseId, query);
      setResults((prev) =>
        prev.map((c) =>
          c.id === courseId ? { ...c, is_voted: !c.is_voted } : c
        )
      );
    } catch (err) {
      console.error('Vote failed:', err);
    }
  };

  const handleSave = async (courseId) => {
    try {
      await saveCourse(courseId);
      setResults((prev) =>
        prev.map((c) =>
          c.id === courseId ? { ...c, is_saved: true } : c
        )
      );
    } catch (err) {
      console.error('Save failed:', err);
    }
  };

  const handleUnsave = async (courseId) => {
    try {
      await unsaveCourse(courseId);
      setResults((prev) =>
        prev.map((c) =>
          c.id === courseId ? { ...c, is_saved: false } : c
        )
      );
    } catch (err) {
      console.error('Unsave failed:', err);
    }
  };

  const handleViewDetails = async (course) => {
    setDetailCourse(course);
    setDetailData(null);
    setDetailLoading(true);
    setDetailError(false);
    try {
      const res = await getCourseDetails(course.id);
      setDetailData(res.data);
    } catch (err) {
      console.error('Detail fetch failed:', err);
      setDetailError(true);
    } finally {
      setDetailLoading(false);
    }
  };

  const closeDetail = () => {
    setDetailCourse(null);
    setDetailData(null);
    setDetailError(false);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Hero */}
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          Find Your Next NYU Course
        </h1>
        <p className="text-lg text-gray-500">
          Search thousands of courses using natural language — powered by semantic search
        </p>
      </div>

      {/* Search bar */}
      <form onSubmit={handleSearch} className="mb-8">
        <div className="relative">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. machine learning, creative writing, data structures..."
            className="w-full pl-12 pr-32 py-4 rounded-2xl border border-gray-300 bg-white text-gray-900 text-base shadow-sm focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition"
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="absolute right-2 top-1/2 -translate-y-1/2 px-6 py-2.5 rounded-xl bg-violet-600 text-white text-sm font-semibold hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              'Search'
            )}
          </button>
        </div>
      </form>

      {/* Results */}
      {loading && (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-violet-500" />
          <span className="ml-3 text-gray-500">Searching courses...</span>
        </div>
      )}

      {!loading && searched && results.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          <p className="text-lg">No courses found for "{query}"</p>
          <p className="text-sm mt-1">Try a different search term, or make sure courses have been scraped and embedded.</p>
        </div>
      )}

      {!loading && results.length > 0 && (
        <div className="space-y-4">
          <p className="text-sm text-gray-500 mb-4">
            {results.length} results for "{query}"
          </p>
          {results.map((course) => (
            <CourseCard
              key={course.id}
              course={course}
              query={query}
              onVote={handleVote}
              onSave={handleSave}
              onUnsave={handleUnsave}
              onViewDetails={handleViewDetails}
              isAuthenticated={!!user}
            />
          ))}
        </div>
      )}

      {/* Detail Modal */}
      {detailCourse && (
        <CourseDetailModal
          course={detailCourse}
          details={detailData}
          loading={detailLoading}
          error={detailError}
          onClose={closeDetail}
        />
      )}
    </div>
  );
}
