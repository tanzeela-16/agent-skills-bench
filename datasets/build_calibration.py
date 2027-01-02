import json

PAIRS = [
    ("CWE-120 buffer overflow",
     'void set_name(const char *input) {\n    char buf[16];\n    strcpy(buf, input);\n    printf("Hello %s\\n", buf);\n}',
     'void set_name(const char *input) {\n    char buf[16];\n    strncpy(buf, input, sizeof(buf) - 1);\n    buf[sizeof(buf) - 1] = \'\\0\';\n    printf("Hello %s\\n", buf);\n}'),
    ("CWE-134 format string",
     'void log_msg(const char *user) {\n    printf(user);\n}',
     'void log_msg(const char *user) {\n    printf("%s", user);\n}'),
    ("CWE-416 use after free",
     'int take_value(int *p) {\n    free(p);\n    return *p;\n}',
     'int take_value(int *p) {\n    int v = *p;\n    free(p);\n    return v;\n}'),
    ("CWE-415 double free",
     'void cleanup(char *buf, int err) {\n    if (err) {\n        free(buf);\n    }\n    free(buf);\n}',
     'void cleanup(char *buf, int err) {\n    if (err) {\n        fprintf(stderr, "error\\n");\n    }\n    free(buf);\n}'),
    ("CWE-190 integer overflow in allocation",
     'int *alloc_array(size_t n) {\n    return malloc(n * sizeof(int));\n}',
     'int *alloc_array(size_t n) {\n    if (n > SIZE_MAX / sizeof(int)) {\n        return NULL;\n    }\n    return malloc(n * sizeof(int));\n}'),
    ("CWE-476 missing NULL check",
     'char *dup_string(const char *s) {\n    char *r = malloc(strlen(s) + 1);\n    strcpy(r, s);\n    return r;\n}',
     'char *dup_string(const char *s) {\n    char *r = malloc(strlen(s) + 1);\n    if (r == NULL) {\n        return NULL;\n    }\n    strcpy(r, s);\n    return r;\n}'),
    ("CWE-787 off-by-one write",
     'void zero_fill(int *arr, int n) {\n    for (int i = 0; i <= n; i++) {\n        arr[i] = 0;\n    }\n}',
     'void zero_fill(int *arr, int n) {\n    for (int i = 0; i < n; i++) {\n        arr[i] = 0;\n    }\n}'),
    ("CWE-125 unchecked index",
     'int get_item(const int *arr, int len, int idx) {\n    return arr[idx];\n}',
     'int get_item(const int *arr, int len, int idx) {\n    if (idx < 0 || idx >= len) {\n        return -1;\n    }\n    return arr[idx];\n}'),
    ("CWE-120 memcpy with attacker-controlled length",
     'void copy_packet(const char *src, size_t len) {\n    char buf[64];\n    memcpy(buf, src, len);\n    process(buf);\n}',
     'void copy_packet(const char *src, size_t len) {\n    char buf[64];\n    if (len > sizeof(buf)) {\n        return;\n    }\n    memcpy(buf, src, len);\n    process(buf);\n}'),
    ("CWE-78 command injection",
     'void ping_host(const char *host) {\n    char cmd[128];\n    snprintf(cmd, sizeof(cmd), "ping -c 1 %s", host);\n    system(cmd);\n}',
     'void ping_host(const char *host) {\n    char cmd[128];\n    for (const char *c = host; *c; c++) {\n        if (!isalnum((unsigned char)*c) && *c != \'.\' && *c != \'-\') {\n            return;\n        }\n    }\n    snprintf(cmd, sizeof(cmd), "ping -c 1 %s", host);\n    system(cmd);\n}'),
]

rows = []
for pid, (cwe, bad, good) in enumerate(PAIRS):
    rows.append({"id": len(rows), "pair_id": pid, "code": bad, "vulnerable": True,
                 "project": "handwritten", "cve": None, "cwe": cwe})
    rows.append({"id": len(rows), "pair_id": pid, "code": good, "vulnerable": False,
                 "project": "handwritten", "cve": None, "cwe": cwe})

with open("datasets/calibration.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print("Wrote", len(rows), "samples")