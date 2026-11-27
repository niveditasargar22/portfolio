function SkillsPage({ content, skills }) {
  const skillsByCategory = skills.reduce((groups, skill) => {
    groups[skill.category] = [...(groups[skill.category] || []), skill]
    return groups
  }, {})

  return (
    <section className="section skills-section">
      <div className="section-label"><span>02</span> Expertise</div>
      <div className="section-heading">
        <h2>{content.title}</h2>
        <p>{content.subtitle}</p>
      </div>
      <div className="skills-grid">
        {Object.entries(skillsByCategory).map(([category, items], index) => (
          <article className="skill-card" key={category}>
            <div className="skill-number">0{index + 1}</div>
            <h3>{category}</h3>
            <div className="skill-tags">{items.map((item) => <span key={item.id}>{item.name}</span>)}</div>
          </article>
        ))}
      </div>
    </section>
  )
}

export default SkillsPage
