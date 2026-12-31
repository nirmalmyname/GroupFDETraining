# ai-assist — AI-assisted work disclosure

The brief requires AI help to be disclosed. This folder holds the transcript of the Claude Code
session (2026-12-28 to 2026-12-31) that produced the skeleton, discovery and value documents, and
the synthetic data pack.

| File | What |
|------|------|
| `claude-code-session-2026-12-28_to_31.chat` | Jupyter AI chat export (JSON), **redacted** |

**What was redacted:** the AWS account IDs, IAM role ARN, SageMaker domain IDs, Studio URL
subdomain, user-profile name and EFS access point. Also other trainees' SageMaker space names and
names, which appeared in a space listing. These were replaced with placeholders such as
`<AWS_ACCOUNT_ID>`, `<DOMAIN_ID_1>`, `<OTHER_SPACE_07>` and `<REDACTED>`. No credentials or tokens
were present.

**Snapshot:** taken on 2026-12-31. The live chat file (`~/untitled.chat`) is not in the repo and
keeps growing. Redact a new snapshot the same way before committing it.
