---
name: security-audit
description: Decide whether a code snippet contains a security vulnerability
---
# Security Audit
Check the code for: SQL injection, command injection, hardcoded secrets,
path traversal, insecure deserialization, unsafe eval/exec, weak crypto,
missing input validation, and unsafe use of user-controlled data.

Rules:
- Only report a vulnerability if user-controlled or untrusted data
  actually reaches a dangerous operation.
- Parameterized queries, input validation, and safe APIs are NOT vulnerabilities.
- When unsure, prefer "false" over a speculative flag.