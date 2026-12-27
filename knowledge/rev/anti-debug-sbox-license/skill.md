# Skill: Anti-debug constructor + obfuscated S-box license check (BypassCTF "tweaked")

**Category:** Reverse engineering / ELF licensing check with decoy verifier.

## Tells
- Stripped-looking C binary with a `boot` constructor (`.init_array`) calling `ptrace(PTRACE_TRACEME,0,0,0)` and decrypting global arrays with a key chosen by the ptrace return value (0x3C when untraced, 0xC3 when traced).
- Two verifiers: a simple `verify_license` (input^DKEY == DCT) that looks like the answer, plus a table-driven check in `main`.
- A gate like `((n*n - n) & 1) != 0` — always false; it is a dead-code trap. Watch for obfuscated branch conditions that simplify to constants.
- Loop index 0 special-cased with constants instead of reading the encrypted table (compiler artifact or deliberate twist); verify index 0 against the constants in the disassembly.
- Byte-wise S-box + add + rotate + XOR check: `rol8((K1[i] + SBOX[x[i]]) & 0xFF, R[i]&7) ^ K2[i] == TGT[i]`.

## Method
1. List symbols/strings; disassemble `main`, `boot`, and any `.init_array` function.
2. Replicate the constructor exactly: recover the key from the ptrace result for a normal (non-debugged) run and XOR-decrypt every table, including the special index-0 constants.
3. Invert the per-position transformation: `need = (ror8(TGT[i]^K2[i], R[i]&7) - K1[i]) & 0xFF`, then `x[i] = invSBOX[need]`. Confirm SBOX is a permutation and the recovered bytes are printable.
4. Verify locally by running the binary with the candidate argument (ptrace succeeds outside a debugger) and then with the CTFd attempt API.
