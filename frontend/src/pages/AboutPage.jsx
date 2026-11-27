function AboutPage({ content }) {
  return (
    <section className="section about-section">
      <div className="section-label"><span>01</span> About me</div>
      <div className="about-content">
        <h2>{content.title}</h2>
        <div className="about-copy">
          {content.body.split(/\n{2,}/).map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
        </div>
      </div>
    </section>
  )
}

export default AboutPage
