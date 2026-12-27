CUTTLEFISH
nc <host> <port>

Files: the challenge binary (cuttlefish) and the exact runtime libc it is served with.
Run locally with the shipped libc:
  ./ld-linux-x86-64.so.2 --library-path . ./cuttlefish
