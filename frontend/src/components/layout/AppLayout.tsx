import { CalendarDays, LogOut, Ticket, ShieldCheck } from 'lucide-react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'

import { useAuth } from '@/context/useAuth'

export function AppLayout() {
  const { user, isAdmin, logout } = useAuth()
  const navigate = useNavigate()

  function signOut() {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="header-inner">
          <NavLink aria-label="Eventora home" className="brand-lockup" to="/">
            <span className="brand-mark">e</span>
            <span>eventora</span>
          </NavLink>

          <nav aria-label="Main navigation" className="main-nav">
            <NavLink
              className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
              end
              to="/"
            >
              <CalendarDays size={16} />
              <span>Discover</span>
            </NavLink>
            <NavLink
              className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
              to="/bookings"
            >
              <Ticket size={16} />
              <span>My bookings</span>
            </NavLink>
            {isAdmin && (
              <NavLink
                className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
                to="/admin"
              >
                <ShieldCheck size={16} />
                <span>Manage</span>
              </NavLink>
            )}
          </nav>

          <div className="header-account">
            <span className="user-avatar" aria-hidden="true">
              {user?.name.charAt(0).toUpperCase() ?? 'E'}
            </span>
            <span className="header-user-name">{user?.name}</span>
            <button
              aria-label="Sign out"
              className="icon-button signout-button"
              onClick={signOut}
              title="Sign out"
              type="button"
            >
              <LogOut size={17} />
            </button>
          </div>
        </div>
      </header>
      <Outlet />
      <footer className="app-footer">
        <NavLink aria-label="Eventora home" className="brand-lockup footer-brand" to="/">
          <span className="brand-mark">e</span>
          <span>eventora</span>
        </NavLink>
        <span>Experiences worth showing up for.</span>
        <span>© {new Date().getFullYear()} Eventora</span>
      </footer>
    </div>
  )
}
