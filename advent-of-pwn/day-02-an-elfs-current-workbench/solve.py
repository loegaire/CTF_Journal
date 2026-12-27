#!/usr/bin/env python3
"""Build the replacement BIOS, test it locally, or run the remote challenge."""

import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"
BIOS = ARTIFACTS / "bios-256k.bin"
DUMMY_FLAG = ARTIFACTS / "local-flag"


def build() -> None:
    ARTIFACTS.mkdir(exist_ok=True)
    obj = ARTIFACTS / "bios.o"
    code_file = ARTIFACTS / "bios.text"
    subprocess.run(["as", "--32", "-o", obj, ROOT / "bios.S"], check=True)
    subprocess.run(
        ["objcopy", "-O", "binary", "-j", ".text", obj, code_file], check=True
    )
    code = code_file.read_bytes()
    if len(code) > 240:
        raise ValueError(f"BIOS payload is too large: {len(code)} bytes")

    image = bytearray(256 * 1024)
    image[-256 : -256 + len(code)] = code
    # Reset vector 0xfffffff0: far jump to 0xf000:0xff00 (physical 0xffff00).
    # In the low BIOS alias, that is 256 bytes before the end of this image.
    image[-16:-11] = b"\xea\x00\xff\x00\xf0"
    BIOS.write_bytes(image)


def local() -> None:
    DUMMY_FLAG.write_bytes(b"pwn.college{LOCAL_BIOS_TEST_SUCCESS}\0")
    command = [
        "qemu-system-x86_64",
        "-machine", "pc,accel=tcg",
        "-smp", "1",
        "-m", "128M",
        "-no-user-config",
        "-nodefaults",
        "-display", "none",
        "-monitor", "none",
        "-nic", "none",
        "-serial", "stdio",
        "-no-reboot",
        "-drive", f"file={ROOT / 'boot.img'},if=floppy,format=raw,readonly=on",
        "-device", f"loader,file={DUMMY_FLAG},addr=0x100000,force-raw=on",
    ]
    try:
        subprocess.run(command, cwd=ARTIFACTS, timeout=2, check=False)
    except subprocess.TimeoutExpired:
        pass


def remote() -> None:
    # The launcher resolves bios-256k.bin against its current working directory.
    # Feed the locally built image over stdin; no remote compiler is needed.
    command = (
        "d=$(mktemp -d /tmp/elf-bios.XXXXXX); "
        "trap 'rm -rf \"$d\"' EXIT; "
        "cat >\"$d/bios-256k.bin\"; "
        "cd \"$d\"; "
        "timeout 3 /challenge/boot"
    )
    result = subprocess.run(
        ["ssh", "-T", "-o", "BatchMode=yes", "hacker@dojo.pwn.college", command],
        input=BIOS.read_bytes(),
        capture_output=True,
        timeout=15,
        check=False,
    )
    print(result.stdout.decode("utf-8", errors="replace"), end="")
    if result.stderr:
        print(result.stderr.decode("utf-8", errors="replace"), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("build", "local", "remote"), nargs="?", default="build")
    args = parser.parse_args()
    build()
    if args.mode == "local":
        local()
    elif args.mode == "remote":
        remote()
