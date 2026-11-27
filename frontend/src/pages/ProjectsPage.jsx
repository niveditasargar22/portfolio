function ProjectsPage({ content, projects }) {
  return (
    <section className="section projects-section">
      <div className="section-label"><span>03</span> Selected work</div>
      <div className="section-heading projects-heading">
        <h2>{content.title}</h2>
        <p>{content.subtitle}</p>
        <a className="text-link" href="/contact">Start a project <span>↗</span></a>
      </div>
      <div className="projects-grid">
        {projects.map((project) => (
          <article className="project-card" key={project.id}>
            <div className="project-image">
              {project.image_url && <img src={project.image_url} alt={project.title} />}
              <span className="project-number">{String(project.position + 1).padStart(2, '0')}</span>
              {project.project_url
                ? <a className="project-arrow" href={project.project_url} target="_blank" rel="noreferrer" aria-label={`View ${project.title}`}>↗</a>
                : <span className="project-arrow">↗</span>}
            </div>
            <div className="project-meta"><span>{project.category}</span><span>Full-Stack / Analytics</span></div>
            <h3>{project.title}</h3>
            <p>{project.description}</p>
            <div className="project-tags">{project.tags.map((tag) => <span key={tag}>{tag}</span>)}</div>
          </article>
        ))}
      </div>
    </section>
  )
}

export default ProjectsPage
