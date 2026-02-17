import { useState } from 'react';
import { X, Loader2, Clock, MapPin, User, Calendar, ChevronDown, ChevronUp, AlertCircle, Info } from 'lucide-react';

export default function CourseDetailModal({ course, details, loading, error, onClose }) {
  const [expandedSemester, setExpandedSemester] = useState(0);

  if (!course) return null;

  const toggleSemester = (idx) => {
    setExpandedSemester(expandedSemester === idx ? -1 : idx);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/50 backdrop-blur-sm overflow-y-auto py-8">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-3xl mx-4 relative">
        {/* Header */}
        <div className="sticky top-0 bg-white rounded-t-2xl border-b border-gray-100 px-6 py-4 flex items-start justify-between z-10">
          <div className="flex-1 min-w-0 pr-4">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-semibold bg-violet-100 text-violet-800">
                {course.code}
              </span>
              {course.credits && (
                <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-gray-100 text-gray-600">
                  {course.credits} cr
                </span>
              )}
            </div>
            <h2 className="mt-1.5 text-xl font-bold text-gray-900">{course.name}</h2>
            {course.department && (
              <p className="mt-0.5 text-sm text-gray-500">{course.department}</p>
            )}
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-gray-400 hover:text-gray-600 hover:bg-gray-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="px-6 py-5">
          {/* Description from bulletin */}
          {course.description && (
            <div className="mb-5">
              <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-2">Description</h3>
              <p className="text-sm text-gray-700 leading-relaxed">{course.description}</p>
            </div>
          )}

          {/* Loading */}
          {loading && (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="w-6 h-6 animate-spin text-violet-500" />
              <span className="ml-3 text-gray-500">Fetching class details from NYU...</span>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="flex items-center gap-3 p-4 rounded-xl bg-red-50 text-red-700 text-sm">
              <AlertCircle className="w-5 h-5 flex-shrink-0" />
              <p>Failed to load class details. Please try again later.</p>
            </div>
          )}

          {/* No results */}
          {!loading && !error && details && !details.found && (
            <div className="flex items-center gap-3 p-4 rounded-xl bg-amber-50 text-amber-700 text-sm">
              <Info className="w-5 h-5 flex-shrink-0" />
              <p>This course doesn't appear to be offered in any recent semester.</p>
            </div>
          )}

          {/* Semester details */}
          {!loading && !error && details && details.found && (
            <div>
              <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
                Available Semesters ({details.semesters.length})
              </h3>
              <div className="space-y-3">
                {details.semesters.map((sem, idx) => (
                  <div key={sem.semester_code} className="border border-gray-200 rounded-xl overflow-hidden">
                    {/* Semester header */}
                    <button
                      onClick={() => toggleSemester(idx)}
                      className="w-full px-4 py-3 flex items-center justify-between bg-gray-50 hover:bg-gray-100 transition-colors text-left"
                    >
                      <div className="flex items-center gap-3">
                        <span className="font-semibold text-gray-900">{sem.semester_name}</span>
                        <span className="text-xs px-2 py-0.5 rounded-full bg-violet-100 text-violet-700">
                          {sem.section_count} section{sem.section_count !== 1 ? 's' : ''}
                        </span>
                        {sem.instructional_method && (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-blue-50 text-blue-700">
                            {sem.instructional_method}
                          </span>
                        )}
                      </div>
                      {expandedSemester === idx ? (
                        <ChevronUp className="w-4 h-4 text-gray-400" />
                      ) : (
                        <ChevronDown className="w-4 h-4 text-gray-400" />
                      )}
                    </button>

                    {/* Expanded content */}
                    {expandedSemester === idx && (
                      <div className="px-4 py-4 space-y-4">
                        {/* Meta info */}
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                          {sem.hours && (
                            <div className="flex items-center gap-2 text-sm text-gray-600">
                              <Clock className="w-4 h-4 text-gray-400" />
                              <span>{sem.hours}</span>
                            </div>
                          )}
                          {sem.campus_location && (
                            <div className="flex items-center gap-2 text-sm text-gray-600">
                              <MapPin className="w-4 h-4 text-gray-400" />
                              <span>{sem.campus_location}</span>
                            </div>
                          )}
                          {sem.dates && (
                            <div className="flex items-center gap-2 text-sm text-gray-600">
                              <Calendar className="w-4 h-4 text-gray-400" />
                              <span>{sem.dates}</span>
                            </div>
                          )}
                          {sem.component && (
                            <div className="flex items-center gap-2 text-sm text-gray-600">
                              <Info className="w-4 h-4 text-gray-400" />
                              <span>{sem.component}</span>
                            </div>
                          )}
                        </div>

                        {/* Notes / Prerequisites */}
                        {sem.notes && (
                          <div className="p-3 rounded-lg bg-amber-50 text-sm text-amber-800 leading-relaxed">
                            <strong className="block text-xs uppercase tracking-wide text-amber-600 mb-1">
                              Notes / Prerequisites
                            </strong>
                            {sem.notes}
                          </div>
                        )}

                        {/* Registration restrictions */}
                        {sem.registration_restrictions && (
                          <div className="p-3 rounded-lg bg-red-50 text-sm text-red-800 leading-relaxed">
                            <strong className="block text-xs uppercase tracking-wide text-red-600 mb-1">
                              Registration Restrictions
                            </strong>
                            {sem.registration_restrictions}
                          </div>
                        )}

                        {/* Sections table */}
                        {sem.sections.length > 0 && (
                          <div className="overflow-x-auto">
                            <table className="w-full text-sm">
                              <thead>
                                <tr className="border-b border-gray-200">
                                  <th className="text-left py-2 px-2 text-xs font-semibold text-gray-500 uppercase">Section</th>
                                  <th className="text-left py-2 px-2 text-xs font-semibold text-gray-500 uppercase">CRN</th>
                                  <th className="text-left py-2 px-2 text-xs font-semibold text-gray-500 uppercase">Schedule</th>
                                  <th className="text-left py-2 px-2 text-xs font-semibold text-gray-500 uppercase">Instructor</th>
                                  <th className="text-left py-2 px-2 text-xs font-semibold text-gray-500 uppercase">Type</th>
                                </tr>
                              </thead>
                              <tbody>
                                {sem.sections.map((sec) => (
                                  <tr
                                    key={sec.crn}
                                    className={`border-b border-gray-100 ${sec.is_cancelled ? 'opacity-50 line-through' : ''}`}
                                  >
                                    <td className="py-2 px-2 font-medium text-gray-900">{sec.section_number}</td>
                                    <td className="py-2 px-2 text-gray-600">{sec.crn}</td>
                                    <td className="py-2 px-2 text-gray-700">{sec.meets || 'TBA'}</td>
                                    <td className="py-2 px-2 text-gray-600">
                                      <div className="flex items-center gap-1">
                                        <User className="w-3 h-3" />
                                        {sec.instructor}
                                      </div>
                                    </td>
                                    <td className="py-2 px-2">
                                      <span className="text-xs px-1.5 py-0.5 rounded bg-gray-100 text-gray-600">
                                        {sec.schedule_type}
                                      </span>
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-gray-100 px-6 py-3 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-100 transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
