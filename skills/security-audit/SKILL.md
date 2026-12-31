---
name: security-audit
description: Decide whether a C/C++ function contains a security vulnerability
---
# Security Audit (C/C++)

Look for memory-safety and input-handling flaws: out-of-bounds read/write,
buffer overflow, use-after-free, double free, NULL pointer dereference,
integer overflow/underflow feeding a size, index or allocation, uninitialized
memory, format-string bugs, and missing length or bounds validation.

Method:
1. Find where externally influenced values (arguments, lengths, parsed fields)
   reach a memory access, allocation, copy, or free.
2. Check whether a bounds check, size check, NULL check, or ownership rule
   guards that path. Risky-looking code that is correctly guarded is NOT a vulnerability.
3. Judge only the function shown. Do not assume bugs in code you cannot see.
4. Report vulnerable only if you can point to a specific unsafe path.
   If you cannot, answer false.