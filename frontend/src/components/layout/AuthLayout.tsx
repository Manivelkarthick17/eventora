import { ArrowUpRight, Sparkles } from 'lucide-react'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

interface AuthLayoutProps {
  children: ReactNode
  kicker: string
  title: string
  description: string
}

export function AuthLayout({
  children,
  kicker,
  title,
  description,
}: AuthLayoutProps) {
  return (
    <main className="auth-page">
      <section className="auth-story">
        <Link aria-label="Eventora home" className="brand-lockup" to="/">
          <span className="brand-mark">e</span>
          <span>eventora</span>
        </Link>
        <div className="auth-story-copy">
          <span className="eyebrow"><Sparkles size={14} /> EXPERIENCES WORTH SHOWING UP FOR</span>
          <h1>
            Not just plans.
            <br />
            <span>Stories you'll tell.</span>
          </h1>
          <p>Find the nights, sounds and moments that stay with you.</p>
        </div>
        <div className="auth-story-bottom">
          <div className="story-orbit" aria-hidden="true">
            <div className="story-orbit-ring" />
            <span>MAKE IT<br />A MOMENT</span>
          </div>
          <span>01 — 03<br />CURATED FOR YOUR CITY</span>
        </div>
      </section>

      <section className="auth-form-side">
        <div className="auth-form-wrap">
          <div className="auth-mobile-brand">
            <span className="brand-mark">e</span>
            <span>eventora</span>
          </div>
          <span className="eyebrow muted-eyebrow">{kicker}</span>
          <h2>{title}</h2>
          <p className="auth-description">{description}</p>
          {children}
          <p className="auth-footnote">
            By continuing, you agree to keep the good times respectful.
            <ArrowUpRight size={13} aria-hidden="true" />
          </p>
        </div>
      </section>
    </main>
  )
}
