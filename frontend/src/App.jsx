import { useEffect, useState } from 'react'
import { apiUrl } from './api.js'
import AdminPanel from './AdminPanel.jsx'
import AboutPage from './pages/AboutPage.jsx'
import ContactPage from './pages/ContactPage.jsx'
import HomePage from './pages/HomePage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import ProjectsPage from './pages/ProjectsPage.jsx'
import SkillsPage from './pages/SkillsPage.jsx'
import './App.css'

const navItems = [
  ['Home', '/'],
  ['About', '/about'],
  ['Skills', '/skills'],
  ['Projects', '/projects'],
  ['Contact', '/contact'],
]

function App() {
  const [menuOpen, setMenuOpen] = useState(false)
  const [portfolio, setPortfolio] = useState(null)
  const [loadError, setLoadError] = useState('')
  const path = window.location.pathname.replace(/\/+$/, '') || '/'

  useEffect(() => {
    fetch(apiUrl('/api/portfolio'))
      .then(async (response) => {
        if (!response.headers.get('content-type')?.includes('application/json')) {
          throw new Error('The API returned a non-JSON response. Check VITE_API_BASE_URL.')
        }
        const result = await response.json()
        if (!response.ok) throw new Error(result.error || 'Could not load portfolio content.')
        setPortfolio(result)
      })
      .catch((error) => setLoadError(error.message))
  }, [])

  if (path === '/admin') {
    return <AdminPanel />
  }

  if (!portfolio) {
    return (
      <main className="portfolio-status">
        <p>{loadError || 'Loading portfolio…'}</p>
        {loadError && <a href="/">Back to home</a>}
      </main>
    )
  }

  const { content, projects, skills } = portfolio
  const pages = {
    '/': <HomePage home={content.home} />,
    '/about': <AboutPage content={content.about} />,
    '/skills': <SkillsPage content={content.skills} skills={skills} />,
    '/projects': <ProjectsPage content={content.projects} projects={projects} />,
    '/contact': <ContactPage content={content.contact} />,
  }
  const pageContent = pages[path] || <NotFoundPage />

  return (
    <div className="site-shell">
      <header className="header">
        <a className="brand" href="/" aria-label="Go to home">
          <span className="brand-mark">P</span><span>Portfolio</span>
        </a>
        <button className="menu-button" type="button" aria-label="Toggle navigation" aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}>
          <span /><span />
        </button>
        <nav className={menuOpen ? 'nav nav-open' : 'nav'}>
          {navItems.map(([label, href]) => (
            <a key={href} href={href} aria-current={path === href ? 'page' : undefined}
              onClick={() => setMenuOpen(false)}>{label}</a>
          ))}
        </nav>
        <a className="header-contact" href="/contact">Let's talk <span>↗</span></a>
      </header>

      <main>{pageContent}</main>

      <footer>
        <a className="brand footer-brand" href="/"><span className="brand-mark">P</span><span>Portfolio</span></a>
        <p>© {new Date().getFullYear()} All rights reserved.</p>
        <a href="/">Back to home ↑</a>
        <a className="footer-admin-link" href="/admin">Admin</a>
      </footer>
    </div>
  )
}

export default App
