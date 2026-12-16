export function AssessmentWorkspace() {
  return (
    <section className="workspace" aria-labelledby="workspace-title">
      <div>
        <p className="eyebrow">ASSESSMENT WORKSPACE</p>
        <h2 id="workspace-title">Start with one exact artifact.</h2>
      </div>
      <p className="workspace-note">
        The assessment engine is not enabled in this bootstrap. Artifact
        hashing, evidence parsing and verification will be introduced behind
        the domain and contract boundaries in subsequent implementation work.
      </p>
    </section>
  );
}
