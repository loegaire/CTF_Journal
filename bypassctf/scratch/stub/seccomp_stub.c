typedef unsigned long size_t;
void *seccomp_init(unsigned int def) { (void)def; return (void*)1; }
int seccomp_rule_add(void *ctx, unsigned int action, int syscall, unsigned int arg_cnt, ...) { (void)ctx;(void)action;(void)syscall;(void)arg_cnt; return 0; }
int seccomp_load(void *ctx) { (void)ctx; return 0; }
int seccomp_release(void *ctx) { (void)ctx; return 0; }
