# Compliance Checklist for Production Use

This server ships with synthetic data only. Before pointing it at real PHI, walk this checklist with your compliance team.

## HIPAA

- [ ] BAA in place with your LLM provider (Anthropic, OpenAI, Google, Microsoft all sign at enterprise tier as of 2026).
- [ ] BAA with your hosting provider (AWS, GCP, Azure all have HIPAA-eligible service tiers).
- [ ] BAA with this server's operator if it is not you.
- [ ] Encryption in transit (TLS 1.2+ for HTTP transport).
- [ ] Encryption at rest for the data store backing the patient adapter.
- [ ] Audit log destination is tamper-evident (write-once S3 bucket, append-only log table, your SIEM).
- [ ] Access control: only authorized agents have OAuth tokens with `clinical:read`.
- [ ] Minimum necessary: tools return only fields needed for the use case.
- [ ] Patient identifier handling: MRN is treated as identifier, not authenticator.
- [ ] Breach notification process documented and rehearsed.

## State and Federal

- [ ] HITECH Act requirements addressed (you inherit most of these from your HIPAA posture).
- [ ] 42 CFR Part 2 if any of the data crosses into substance-use treatment.
- [ ] State privacy laws layered on top (California CMIA, Texas medical privacy, Washington My Health My Data Act).

## Operational

- [ ] On-call rotation includes someone who can read structured audit logs.
- [ ] Tabletop incident response exercise run at least annually.
- [ ] Annual access review for OAuth client registrations.
- [ ] Token rotation policy (max 1 hour token TTL recommended for agents).

## AI-Specific Concerns

- [ ] LLM-generated outputs that touch PHI never logged in raw form to vendor-managed observability tools without BAA.
- [ ] Prompt injection mitigations reviewed (see `docs/SECURITY.md`).
- [ ] Output validation in place for tools that consume LLM-generated arguments.
- [ ] No general-purpose LLM used for clinical decision support without a clinician in the loop.

## Anti-Checklist

Things that look like compliance but aren't.

- A vendor saying "we are HIPAA compliant" without a signed BAA is not compliance.
- A pinky promise from the agent vendor that they "do not train on customer data" is not compliance. Get it in the contract.
- A red shield icon on the marketing page is not compliance.
- "We use OpenAI Enterprise so we're covered" is not compliance unless the BAA is signed AND the data flow respects it.

When in doubt, write the data flow on a whiteboard, draw a box around every system that touches PHI, and confirm a BAA exists with each one.
