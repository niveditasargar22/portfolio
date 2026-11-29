import { useEffect, useState } from 'react'
import { apiUrl } from './api.js'
import './AdminPanel.css'

const sectionFields = {
  home: [
    ['availability', 'Availability label'],
    ['headline', 'Headline'],
    ['subheadline', 'Short introduction'],
  ],
  about: [
    ['title', 'Section heading'],
    ['body', 'About text', true],
  ],
  skills: [
    ['title', 'Section heading'],
    ['subtitle', 'Short introduction'],
  ],
  projects: [
    ['title', 'Section heading'],
    ['subtitle', 'Short introduction'],
  ],
  contact: [
    ['title', 'Contact heading'],
    ['message', 'Contact message', true],
    ['email', 'Email address'],
    ['linkedin', 'LinkedIn URL'],
    ['github', 'GitHub URL'],
  ],
}

const sectionTitles = {
  home: 'Home',
  about: 'About',
  skills: 'Skills',
  projects: 'Projects',
  contact: 'Contact',
}

const emptyProject = {
  title: '',
  category: '',
  description: '',
  image_url: '',
  project_url: '',
  tags: '',
  position: 0,
}

const emptySkill = { category: '', name: '', position: 0 }

function AdminPanel() {
  const [token, setToken] = useState(() => sessionStorage.getItem('portfolio-admin-token') || '')
  const [data, setData] = useState(null)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [recoveryCode, setRecoveryCode] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [authView, setAuthView] = useState('login')
  const [tab, setTab] = useState('Overview')
  const [projectDraft, setProjectDraft] = useState(null)
  const [skillDraft, setSkillDraft] = useState(null)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function send(path, options = {}, authToken = token) {
    const response = await fetch(apiUrl(`/api${path}`), {
      ...options,
      headers: {
        ...(options.body ? { 'Content-Type': 'application/json' } : {}),
        ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
        ...options.headers,
      },
    })
    const result = await response.json().catch(() => ({}))
    if (!response.ok) throw new Error(result.error || `Request failed (${response.status}).`)
    return result
  }

  async function loadAdmin(authToken = token) {
    const portfolio = await send('/admin/content', {}, authToken)
    setData(portfolio)
  }

  useEffect(() => {
    if (!token) return undefined
    let active = true
    fetch(apiUrl('/api/admin/content'), { headers: { Authorization: `Bearer ${token}` } })
      .then(async (response) => {
        const result = await response.json().catch(() => ({}))
        if (!response.ok) throw new Error(result.error || 'Could not load portfolio content.')
        if (active) setData(result)
      })
      .catch(() => {
        if (!active) return
      sessionStorage.removeItem('portfolio-admin-token')
      setToken('')
    })
    return () => { active = false }
  }, [token])

  async function handleLogin(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const result = await send('/admin/login', {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      }, '')
      sessionStorage.setItem('portfolio-admin-token', result.token)
      setToken(result.token)
      setUsername('')
      setPassword('')
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  async function completePasswordReset(event) {
    event.preventDefault()
    setError('')
    setNotice('')
    if (newPassword !== confirmPassword) {
      setError('Passwords do not match.')
      return
    }
    setBusy(true)
    try {
      const result = await send('/admin/password-reset', {
        method: 'POST',
        body: JSON.stringify({ username, recovery_code: recoveryCode, password: newPassword }),
      }, '')
      setNotice(result.message)
      setRecoveryCode('')
      setNewPassword('')
      setConfirmPassword('')
      setPassword('')
      setAuthView('login')
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  function logout() {
    sessionStorage.removeItem('portfolio-admin-token')
    setToken('')
    setData(null)
    setNotice('')
    setError('')
  }

  async function saveContent(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const updated = await send('/admin/content', {
        method: 'PUT',
        body: JSON.stringify(data.content),
      })
      setData((current) => ({ ...current, content: updated.content }))
      setNotice('Page content saved.')
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  async function saveProject(event) {
    event.preventDefault()
    const { id, ...fields } = projectDraft
    const payload = {
      ...fields,
      tags: fields.tags.split(',').map((tag) => tag.trim()).filter(Boolean),
      position: Number(fields.position) || 0,
    }
    setBusy(true)
    setError('')
    try {
      await send(id ? `/admin/projects/${id}` : '/admin/projects', {
        method: id ? 'PUT' : 'POST',
        body: JSON.stringify(payload),
      })
      setProjectDraft(null)
      setNotice(id ? 'Project updated.' : 'Project added.')
      await loadAdmin()
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  async function deleteProject(project) {
    if (!window.confirm(`Delete "${project.title}"?`)) return
    setError('')
    try {
      await send(`/admin/projects/${project.id}`, { method: 'DELETE' })
      setNotice('Project deleted.')
      await loadAdmin()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function saveSkill(event) {
    event.preventDefault()
    const { id, ...fields } = skillDraft
    const payload = { ...fields, position: Number(fields.position) || 0 }
    setBusy(true)
    setError('')
    try {
      await send(id ? `/admin/skills/${id}` : '/admin/skills', {
        method: id ? 'PUT' : 'POST',
        body: JSON.stringify(payload),
      })
      setSkillDraft(null)
      setNotice(id ? 'Skill updated.' : 'Skill added.')
      await loadAdmin()
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  async function deleteSkill(skill) {
    if (!window.confirm(`Remove "${skill.name}" from your skills?`)) return
    setError('')
    try {
      await send(`/admin/skills/${skill.id}`, { method: 'DELETE' })
      setNotice('Skill removed.')
      await loadAdmin()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  if (!token) {
    return (
      <main className="admin-login">
        <a className="admin-back-link" href="/">← Back to portfolio</a>
        {authView === 'forgot' ? (
          <form className="login-card" onSubmit={completePasswordReset}>
            <div className="admin-eyebrow">Portfolio control room</div>
            <h1>Reset your password.</h1>
            <p>Enter the recovery code configured in the backend, then choose a new password.</p>
            <label htmlFor="reset-admin-username">Admin username</label>
            <input id="reset-admin-username" type="text" autoComplete="username"
              value={username} onChange={(event) => setUsername(event.target.value)} required />
            <label htmlFor="admin-recovery-code">Recovery code</label>
            <input id="admin-recovery-code" type="password" autoComplete="off"
              value={recoveryCode} onChange={(event) => setRecoveryCode(event.target.value)} required />
            <label htmlFor="new-admin-password">New password</label>
            <input id="new-admin-password" type="password" autoComplete="new-password"
              minLength="12" maxLength="1024" value={newPassword}
              onChange={(event) => setNewPassword(event.target.value)} required />
            <label htmlFor="confirm-admin-password">Confirm new password</label>
            <input id="confirm-admin-password" type="password" autoComplete="new-password"
              minLength="12" maxLength="1024" value={confirmPassword}
              onChange={(event) => setConfirmPassword(event.target.value)} required />
            {error && <div className="admin-alert admin-alert-error" role="alert">{error}</div>}
            {notice && <div className="admin-alert admin-alert-success" role="status">{notice}</div>}
            <button className="admin-primary-button" disabled={busy}>{busy ? 'Updating…' : 'Update password'} <span>↗</span></button>
            <button type="button" className="login-link" onClick={() => { setAuthView('login'); setError(''); setNotice('') }}>
              Back to sign in
            </button>
          </form>
        ) : (
          <form className="login-card" onSubmit={handleLogin}>
            <div className="admin-eyebrow">Portfolio control room</div>
            <h1>Welcome back.</h1>
            <p>Sign in to update your pages, projects, and skills.</p>
            <label htmlFor="admin-username">Admin username</label>
            <input id="admin-username" type="text" autoComplete="username"
              value={username} onChange={(event) => setUsername(event.target.value)} required />
            <label htmlFor="admin-password">Admin password</label>
            <input id="admin-password" type="password" autoComplete="current-password"
              value={password} onChange={(event) => setPassword(event.target.value)} required />
            {error && <div className="admin-alert admin-alert-error" role="alert">{error}</div>}
            {notice && <div className="admin-alert admin-alert-success" role="status">{notice}</div>}
            <button className="admin-primary-button" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'} <span>↗</span></button>
            <button type="button" className="login-link" onClick={() => { setAuthView('forgot'); setError(''); setNotice('') }}>
              Forgot password?
            </button>
          </form>
        )}
      </main>
    )
  }

  if (!data) {
    return <main className="admin-loading"><p>{error || 'Loading your portfolio…'}</p></main>
  }

  const tabs = ['Overview', 'Page content', 'Projects', 'Skills']
  const groupedSkills = data.skills.reduce((groups, skill) => {
    groups[skill.category] = [...(groups[skill.category] || []), skill]
    return groups
  }, {})

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
        <a className="admin-brand" href="/"><span className="brand-mark">P</span><span>Portfolio<span className="admin-brand-sub">ADMIN</span></span></a>
        <div className="admin-side-label">Workspace</div>
        <nav className="admin-tabs" aria-label="Admin sections">
          {tabs.map((item, index) => (
            <button type="button" className={tab === item ? 'admin-tab active' : 'admin-tab'}
              key={item} onClick={() => { setTab(item); setError(''); setNotice('') }}>
              <span className="admin-tab-number">0{index + 1}</span>{item}
            </button>
          ))}
        </nav>
        <div className="admin-sidebar-bottom">
          <a href="/" className="view-site-link">↗ View live portfolio</a>
          <button type="button" className="logout-button" onClick={logout}>Sign out <span>↗</span></button>
        </div>
      </aside>

      <main className="admin-main">
        <header className="admin-topbar">
          <div><span className="admin-top-eyebrow">Portfolio / Admin</span><span className="admin-online"><i /> Database connected</span></div>
          <a href="/" className="admin-mobile-site">View site ↗</a>
        </header>
        <div className="admin-content">
          <div className="admin-page-heading">
            <div className="admin-eyebrow">Your workspace</div>
            <h1>{tab === 'Overview' ? 'Good to see you.' : tab}</h1>
            <p>{tab === 'Overview' ? 'Manage your portfolio content from one place.' : `Update the ${tab.toLowerCase()} shown on your portfolio.`}</p>
          </div>

          {error && <div className="admin-alert admin-alert-error" role="alert">{error}</div>}
          {notice && <div className="admin-alert admin-alert-success" role="status">{notice}</div>}

          {tab === 'Overview' && (
            <>
              <div className="admin-stat-grid">
                <article className="admin-stat-card"><span>Published projects</span><strong>{data.projects.length}</strong><small>Displayed on your portfolio</small></article>
                <article className="admin-stat-card"><span>Skills listed</span><strong>{data.skills.length}</strong><small>Across {new Set(data.skills.map((skill) => skill.category)).size} categories</small></article>
                <article className="admin-stat-card"><span>Editable pages</span><strong>{Object.keys(data.content).length}</strong><small>Home through contact</small></article>
              </div>
              <section className="admin-panel overview-panel">
                <div className="admin-panel-heading"><div><span className="admin-eyebrow">Quick edit</span><h2>Make a change</h2></div></div>
                <div className="quick-edit-grid">
                  <button type="button" onClick={() => setTab('Page content')}><span>01</span><strong>Update page copy</strong><small>Edit your introduction, about, and contact details.</small><b>↗</b></button>
                  <button type="button" onClick={() => { setTab('Projects'); setProjectDraft({ ...emptyProject }) }}><span>02</span><strong>Add a project</strong><small>Showcase a new piece of work.</small><b>↗</b></button>
                  <button type="button" onClick={() => { setTab('Skills'); setSkillDraft({ ...emptySkill }) }}><span>03</span><strong>Add a skill</strong><small>Keep your skills and tools current.</small><b>↗</b></button>
                </div>
              </section>
            </>
          )}

          {tab === 'Page content' && (
            <form onSubmit={saveContent} className="admin-content-form">
              {Object.entries(sectionFields).map(([section, fields]) => (
                <section className="admin-panel content-editor" key={section}>
                  <div className="admin-panel-heading"><div><span className="admin-eyebrow">Page section</span><h2>{sectionTitles[section]}</h2></div></div>
                  {fields.map(([field, label, multiline]) => (
                    <label className="admin-field" key={field}>
                      <span>{label}</span>
                      {multiline
                        ? <textarea rows={section === 'about' ? 8 : 3} value={data.content[section][field]}
                            onChange={(event) => setData((current) => ({
                              ...current,
                              content: { ...current.content, [section]: { ...current.content[section], [field]: event.target.value } },
                            }))} />
                        : <input value={data.content[section][field]}
                            onChange={(event) => setData((current) => ({
                              ...current,
                              content: { ...current.content, [section]: { ...current.content[section], [field]: event.target.value } },
                            }))} />}
                    </label>
                  ))}
                </section>
              ))}
              <button className="admin-primary-button admin-save-button" disabled={busy}>{busy ? 'Saving…' : 'Save page content'} <span>↗</span></button>
            </form>
          )}

          {tab === 'Projects' && (
            <section className="admin-panel">
              <div className="admin-panel-heading">
                <div><span className="admin-eyebrow">Portfolio work</span><h2>{data.projects.length} projects</h2></div>
                {!projectDraft && <button className="admin-secondary-button" onClick={() => setProjectDraft({ ...emptyProject })}>＋ Add project</button>}
              </div>
              {projectDraft && (
                <form className="admin-editor-form" onSubmit={saveProject}>
                  <h3>{projectDraft.id ? 'Edit project' : 'New project'}</h3>
                  <div className="admin-form-grid">
                    <label className="admin-field"><span>Project title</span><input required value={projectDraft.title} onChange={(event) => setProjectDraft({ ...projectDraft, title: event.target.value })} /></label>
                    <label className="admin-field"><span>Category</span><input required value={projectDraft.category} onChange={(event) => setProjectDraft({ ...projectDraft, category: event.target.value })} /></label>
                    <label className="admin-field admin-field-full"><span>Description</span><textarea required rows="3" value={projectDraft.description} onChange={(event) => setProjectDraft({ ...projectDraft, description: event.target.value })} /></label>
                    <label className="admin-field admin-field-full"><span>Image URL</span><input value={projectDraft.image_url} onChange={(event) => setProjectDraft({ ...projectDraft, image_url: event.target.value })} /></label>
                    <label className="admin-field admin-field-full"><span>Project URL</span><input value={projectDraft.project_url} onChange={(event) => setProjectDraft({ ...projectDraft, project_url: event.target.value })} /></label>
                    <label className="admin-field admin-field-full"><span>Technologies (comma separated)</span><input value={projectDraft.tags} onChange={(event) => setProjectDraft({ ...projectDraft, tags: event.target.value })} /></label>
                  </div>
                  <div className="admin-form-actions"><button className="admin-primary-button" disabled={busy}>{busy ? 'Saving…' : 'Save project'} <span>↗</span></button><button type="button" className="admin-cancel-button" onClick={() => setProjectDraft(null)}>Cancel</button></div>
                </form>
              )}
              <div className="admin-record-list">
                {data.projects.map((project) => (
                  <article className="admin-record" key={project.id}>
                    <img src={project.image_url} alt="" />
                    <div className="admin-record-copy"><span>{project.category}</span><strong>{project.title}</strong><small>{(project.tags || []).join(' · ')}</small></div>
                    <div className="admin-record-actions">
                      <button type="button" onClick={() => setProjectDraft({ ...project, tags: (project.tags || []).join(', ') })}>Edit</button>
                      <button type="button" className="admin-delete-button" onClick={() => deleteProject(project)}>Delete</button>
                    </div>
                  </article>
                ))}
                {data.projects.length === 0 && <p className="admin-empty">No projects yet. Add one to feature it on your portfolio.</p>}
              </div>
            </section>
          )}

          {tab === 'Skills' && (
            <section className="admin-panel">
              <div className="admin-panel-heading">
                <div><span className="admin-eyebrow">Tools & expertise</span><h2>{data.skills.length} skills</h2></div>
                {!skillDraft && <button className="admin-secondary-button" onClick={() => setSkillDraft({ ...emptySkill })}>＋ Add skill</button>}
              </div>
              {skillDraft && (
                <form className="admin-editor-form" onSubmit={saveSkill}>
                  <h3>{skillDraft.id ? 'Edit skill' : 'New skill'}</h3>
                  <div className="admin-form-grid">
                    <label className="admin-field"><span>Skill name</span><input required value={skillDraft.name} onChange={(event) => setSkillDraft({ ...skillDraft, name: event.target.value })} /></label>
                    <label className="admin-field"><span>Category</span><input required placeholder="Frontend, Backend, Data & BI…" value={skillDraft.category} onChange={(event) => setSkillDraft({ ...skillDraft, category: event.target.value })} /></label>
                  </div>
                  <div className="admin-form-actions"><button className="admin-primary-button" disabled={busy}>{busy ? 'Saving…' : 'Save skill'} <span>↗</span></button><button type="button" className="admin-cancel-button" onClick={() => setSkillDraft(null)}>Cancel</button></div>
                </form>
              )}
              <div className="admin-skill-list">
                {Object.entries(groupedSkills).map(([category, skills]) => (
                  <div className="admin-skill-group" key={category}>
                    <h3>{category}</h3>
                    {skills.map((skill) => (
                      <div className="admin-skill-row" key={skill.id}>
                        <span>{skill.name}</span>
                        <div className="admin-record-actions">
                          <button type="button" onClick={() => setSkillDraft({ ...skill })}>Edit</button>
                          <button type="button" className="admin-delete-button" onClick={() => deleteSkill(skill)}>Remove</button>
                        </div>
                      </div>
                    ))}
                  </div>
                ))}
                {data.skills.length === 0 && <p className="admin-empty">No skills added yet.</p>}
              </div>
            </section>
          )}
        </div>
      </main>
    </div>
  )
}

export default AdminPanel
