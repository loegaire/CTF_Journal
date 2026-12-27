typedef unsigned int u32;
void *seccomp_init(u32 def) { return (void*)0x12340; }
int seccomp_rule_add(void *ctx, u32 action, int syscall, unsigned int arg_cnt, ...) { return 0; }
int seccomp_load(void *ctx) { return 0; }
void seccomp_release(void *ctx) {}
