import { Navigate, Outlet, useLocation } from 'react-router-dom'

import { useAuth } from '@/context/useAuth'

interface ProtectedRouteProps {
  requireAdmin?: boolean
}

export function ProtectedRoute({ requireAdmin = false }: ProtectedRouteProps) {
  const { isAuthenticated, isAdmin } = useAuth()
  const location = useLocation()

  if (!isAuthenticated) {
    return (
      <Navigate
        replace
        to="/login"
        state={{ from: { pathname: location.pathname } }}
      />
    )
  }

  if (requireAdmin && !isAdmin) {
    return <Navigate replace to="/" />
  }

  return <Outlet />
}
