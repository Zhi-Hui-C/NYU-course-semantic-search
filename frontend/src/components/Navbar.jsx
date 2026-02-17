import { useAuth } from '../AuthContext';
import { Link, useLocation } from 'react-router-dom';
import { Search, BookMarked, LogOut, LogIn, UserPlus } from 'lucide-react';

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();

  const linkClass = (path) =>
    `flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      location.pathname === path
        ? 'bg-violet-100 text-violet-700'
        : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
    }`;

  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2 text-xl font-bold text-violet-700">
            <Search className="w-6 h-6" />
            NYU Course Search
          </Link>

          {/* Nav links */}
          <div className="flex items-center gap-2">
            <Link to="/" className={linkClass('/')}>
              <Search className="w-4 h-4" />
              Search
            </Link>

            {user && (
              <Link to="/saved" className={linkClass('/saved')}>
                <BookMarked className="w-4 h-4" />
                Saved
              </Link>
            )}

            {user ? (
              <div className="flex items-center gap-3 ml-4">
                <span className="text-sm text-gray-500">
                  {user.username}
                </span>
                <button
                  onClick={logout}
                  className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium text-gray-600 hover:bg-red-50 hover:text-red-600 transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                  Logout
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-1 ml-4">
                <Link to="/login" className={linkClass('/login')}>
                  <LogIn className="w-4 h-4" />
                  Login
                </Link>
                <Link to="/register" className={linkClass('/register')}>
                  <UserPlus className="w-4 h-4" />
                  Register
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
