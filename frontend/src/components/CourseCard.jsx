import { ThumbsUp, BookmarkPlus, BookmarkCheck, Eye } from 'lucide-react';

export default function CourseCard({
  course,
  query,
  onVote,
  onSave,
  onUnsave,
  onViewDetails,
  isAuthenticated,
}) {
  const similarity = course.distance != null ? ((1 - course.distance) * 100).toFixed(1) : null;

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow p-5">
      {/* Header */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-semibold bg-violet-100 text-violet-800">
              {course.code}
            </span>
            {course.credits && (
              <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-gray-100 text-gray-600">
                {course.credits} cr
              </span>
            )}
            {similarity && (
              <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-green-100 text-green-700">
                {similarity}% match
              </span>
            )}
          </div>
          <h3 className="mt-1.5 text-lg font-semibold text-gray-900 leading-snug">
            {course.name}
          </h3>
          {course.department && (
            <p className="mt-0.5 text-sm text-gray-500">{course.department}</p>
          )}
        </div>
      </div>

      {/* Description */}
      {course.description && (
        <p className="mt-3 text-sm text-gray-600 leading-relaxed line-clamp-3">
          {course.description}
        </p>
      )}

      {/* Actions */}
      <div className="mt-4 flex items-center gap-2 flex-wrap">
        {/* View details button */}
        <button
          onClick={() => onViewDetails(course)}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-blue-50 text-blue-700 hover:bg-blue-100 transition-colors"
        >
          <Eye className="w-3.5 h-3.5" />
          View Details
        </button>

        {isAuthenticated && (
          <>
            {/* Thumbs up */}
            <button
              onClick={() => onVote(course.id)}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                course.is_voted
                  ? 'bg-yellow-100 text-yellow-700 hover:bg-yellow-200'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              <ThumbsUp className={`w-3.5 h-3.5 ${course.is_voted ? 'fill-yellow-500' : ''}`} />
              {course.is_voted ? 'Relevant' : 'Mark Relevant'}
            </button>

            {/* Save/Unsave */}
            {course.is_saved ? (
              <button
                onClick={() => onUnsave(course.id)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-violet-100 text-violet-700 hover:bg-violet-200 transition-colors"
              >
                <BookmarkCheck className="w-3.5 h-3.5 fill-violet-500" />
                Saved
              </button>
            ) : (
              <button
                onClick={() => onSave(course.id)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-gray-100 text-gray-600 hover:bg-gray-200 transition-colors"
              >
                <BookmarkPlus className="w-3.5 h-3.5" />
                Save
              </button>
            )}
          </>
        )}
      </div>
    </div>
  );
}
