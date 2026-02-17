import { useState, useEffect } from 'react';
import { getSavedCourses, unsaveCourse } from '../api';
import { useAuth } from '../AuthContext';
import { BookMarked, Trash2, Loader2, ExternalLink } from 'lucide-react';
import { Navigate } from 'react-router-dom';

export default function SavedPage() {
  const { user } = useAuth();
  const [saved, setSaved] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    getSavedCourses()
      .then((res) => setSaved(res.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [user]);

  if (!user) return <Navigate to="/login" />;

  const handleRemove = async (courseId) => {
    try {
      await unsaveCourse(courseId);
      setSaved((prev) => prev.filter((s) => s.course.id !== courseId));
    } catch (err) {
      console.error('Remove failed:', err);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-6">
        <BookMarked className="w-7 h-7 text-violet-600" />
        <h1 className="text-2xl font-bold text-gray-900">Saved Courses</h1>
        <span className="text-sm text-gray-500">({saved.length})</span>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-violet-500" />
        </div>
      ) : saved.length === 0 ? (
        <div className="text-center py-16 text-gray-500">
          <BookMarked className="w-12 h-12 mx-auto mb-3 text-gray-300" />
          <p className="text-lg">No saved courses yet</p>
          <p className="text-sm mt-1">Search for courses and save the ones you're interested in</p>
        </div>
      ) : (
        <div className="space-y-3">
          {saved.map((item) => (
            <div
              key={item.id}
              className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 flex items-start justify-between gap-4"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-semibold bg-violet-100 text-violet-800">
                    {item.course.code}
                  </span>
                  {item.course.credits && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-gray-100 text-gray-600">
                      {item.course.credits} cr
                    </span>
                  )}
                </div>
                <h3 className="mt-1.5 text-lg font-semibold text-gray-900">
                  {item.course.name}
                </h3>
                {item.course.description && (
                  <p className="mt-1 text-sm text-gray-600 line-clamp-2">
                    {item.course.description}
                  </p>
                )}
                <p className="mt-2 text-xs text-gray-400">
                  Saved on {new Date(item.created_at).toLocaleDateString()}
                </p>
              </div>
              <button
                onClick={() => handleRemove(item.course.id)}
                className="p-2 rounded-lg text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors"
                title="Remove from saved"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
