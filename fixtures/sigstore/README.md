# Sigstore test fixtures (test-only, non-production)

These files are recorded public test vectors from the
[sigstore-conformance](https://github.com/sigstore/sigstore-conformance) suite
(Apache-2.0), commit `c1624868f2fc2ad15a67159304d70e8d74703294`, directory
`test/assets/bundle-verify/`. They are used only by the offline tests in
`packages/supplylens/tests/test_sigstore_verifier.py`.

| File | Source | Purpose |
|---|---|---|
| `artifact.txt` | `a.txt` | Signed artifact bytes |
| `message-signature.sigstore.json` | `rekor2-happy-path/bundle.sigstore.json` | Bundle v0.3, message signature, Rekor v2 `hashedrekord` 0.0.2 entry with inclusion proof, RFC 3161 timestamp |
| `staging-trusted-root.json` | `rekor2-happy-path/trusted_root.json` | Sigstore **staging** trusted root matching the bundle |
| `dsse.sigstore.json` | `rekor2-dsse-happy-path/bundle.sigstore.json` | DSSE bundle used to test the unsupported-profile path |
| `unrelated-trusted-root.json` | `intoto-with-custom-trust-root/trusted_root.json` | Trust root of an unrelated local test instance |

The bundle was signed by the sigstore-conformance GitHub Actions workflow
identity
`https://github.com/sigstore-conformance/extremely-dangerous-public-oidc-beacon/.github/workflows/extremely-dangerous-oidc-beacon.yml@refs/heads/main`
with issuer `https://token.actions.githubusercontent.com`.

The trusted roots are Sigstore staging and local test-instance material. They
are not production trust roots and must never be configured to verify real
releases. Do not modify these files; negative tests mutate copies in memory.
