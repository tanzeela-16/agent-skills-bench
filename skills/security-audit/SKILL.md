---
name: security-audit
description: Audit code for common security vulnerabilities
---
# Security Audit
When given code, check for: SQL injection, hardcoded secrets,
command injection, path traversal, insecure deserialization.
Return ONLY JSON: {"issues": [{"type": "...", "line": N}]}
Do not flag issues that are not present.