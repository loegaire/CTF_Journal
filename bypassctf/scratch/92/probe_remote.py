import socket, time
HOST='20.207.193.56'; PORT=9101
t0=time.time()
s=socket.create_connection((HOST,PORT),timeout=10)
t1=time.time()
print('connect', round(t1-t0,3))
buf=b''
while b'> ' not in buf:
    d=s.recv(4096); 
    if not d: break
    buf+=d
t2=time.time()
print('banner', round(t2-t1,3), repr(buf))
s.sendall(b'5\n')
t3=time.time()
out=b''
while True:
    try:
        d=s.recv(4096)
    except socket.timeout: break
    if not d: break
    out+=d
    if b'doors close' in out: break
t4=time.time()
print('leave resp', round(t4-t3,3), repr(out))
s.close()
