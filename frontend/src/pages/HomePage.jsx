function HomePage({ home }) {
  const headlineParts = home.headline.split(' that ')

  return (
    <section className="hero-section">
      <div className="hero-copy">
        <p className="availability"><span /> {home.availability}</p>
        <h1>
          {headlineParts.length > 1
            ? <>{headlineParts[0]}<br />that <em>{headlineParts.slice(1).join(' that ')}</em></>
            : home.headline}
        </h1>
        <p className="hero-summary">{home.subheadline}</p>
        <div className="hero-actions">
          <a className="button button-dark" href="/projects">View my work <span>↘</span></a>
          <a className="text-link" href="/contact">Get in touch <span>↗</span></a>
        </div>
      </div>
      <div className="hero-visual" aria-label="Developer workspace">
        <div className="orbit orbit-one" /><div className="orbit orbit-two" />
        <div className="portrait-card">
          <div className="code-window">
            <div className="window-bar"><i /><i /><i /></div>
            <div className="code-lines">
              <span><b>const</b> developer = {'{'}</span>
              <span>&nbsp;&nbsp;stack: <strong>"Full Stack"</strong>,</span>
              <span>&nbsp;&nbsp;data: <strong>"BI & Analytics"</strong>,</span>
              <span>&nbsp;&nbsp;passion: <strong>true</strong></span>
              <span>{'}'};</span>
            </div>
          </div>
        </div>
        <div className="metric-card metric-one"><strong>IT</strong><span>Degree</span></div>
        <div className="metric-card metric-two"><strong>3+</strong><span>Industries</span></div>
      </div>
    </section>
  )
}

export default HomePage
