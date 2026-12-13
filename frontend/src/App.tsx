import { lazy, Suspense } from 'react'
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import { Toaster } from 'sonner'

import { AppLayout } from '@/components/layout/AppLayout'
import { AuthProvider } from '@/context/AuthContext'
import { ProtectedRoute } from '@/routes/ProtectedRoute'
import './App.css'

const AdminPage = lazy(() =>
  import('@/features/admin/AdminPage').then((module) => ({
    default: module.AdminPage,
  })),
)
const LoginPage = lazy(() =>
  import('@/features/auth/LoginPage').then((module) => ({
    default: module.LoginPage,
  })),
)
const RegisterPage = lazy(() =>
  import('@/features/auth/RegisterPage').then((module) => ({
    default: module.RegisterPage,
  })),
)
const BookingsPage = lazy(() =>
  import('@/features/bookings/BookingsPage').then((module) => ({
    default: module.BookingsPage,
  })),
)
const EventsPage = lazy(() =>
  import('@/features/events/EventsPage').then((module) => ({
    default: module.EventsPage,
  })),
)

function NotFoundPage() {
  return (
    <main className="page-content not-found-page">
      <span className="eyebrow muted-eyebrow">404 · THIS ISN'T THE VENUE</span>
      <h1>Looks like a wrong turn.</h1>
      <p>The page you're looking for has moved or doesn't exist.</p>
      <Link className="button button-dark" to="/">
        Back to discovery
      </Link>
    </main>
  )
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<div aria-busy="true" className="route-loading">Loading Eventora…</div>}>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route element={<ProtectedRoute />}>
              <Route element={<AppLayout />}>
                <Route index element={<EventsPage />} />
                <Route path="bookings" element={<BookingsPage />} />
                <Route element={<ProtectedRoute requireAdmin />}>
                  <Route path="admin" element={<AdminPage />} />
                </Route>
                <Route path="*" element={<NotFoundPage />} />
              </Route>
            </Route>
          </Routes>
        </Suspense>
        <Toaster
          closeButton
          position="top-right"
          toastOptions={{
            classNames: {
              toast: 'eventora-toast',
            },
          }}
        />
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App
