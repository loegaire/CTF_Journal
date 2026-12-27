obelisk

nc <HOST> <PORT>

Files:
  obelisk                   the service (x86-64, PIE, full RELRO, stripped)
  libc.so.6                 the libc the service runs against
  ld-linux-x86-64.so.2      matching loader

Run locally with the shipped libc:
  ./ld-linux-x86-64.so.2 --library-path . ./obelisk

The service reads a length-prefixed program (4-byte little-endian length,
then that many bytes) on stdin and executes it. Figure out the rest.
