function ContactPage({ content }) {
  return (
    <section className="contact-section">
      <div className="contact-orbit" />
      <div className="section-label"><span>04</span> Contact</div>
      <div className="contact-content">
        <h2>{content.title}</h2>
        <p>{content.message}</p>
        <a className="button button-light" href={`mailto:${content.email}`}>{content.email} <span>↗</span></a>
      </div>
      <div className="contact-links">
        {content.linkedin && <a href={content.linkedin} target="_blank" rel="noreferrer">LinkedIn <span>↗</span></a>}
        {content.github && <a href={content.github} target="_blank" rel="noreferrer">GitHub <span>↗</span></a>}
      </div>
    </section>
  )
}

export default ContactPage
