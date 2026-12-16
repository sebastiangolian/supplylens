export function PlaygroundWorkspace() {
  return (
    <section className="playground" aria-labelledby="playground-title">
      <div>
        <p className="eyebrow">INTERACTIVE PLAYGROUND</p>
        <h2 id="playground-title">Explore evidence, not assumptions.</h2>
      </div>
      <p className="workspace-note">
        The browser playground will use the shared report contract and browser
        capabilities only. No artifact or evidence data is sent to a service.
      </p>
    </section>
  );
}
