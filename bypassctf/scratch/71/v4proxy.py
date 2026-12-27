import socket, threading, sys, time
LISTEN=('127.0.0.1', 18080)
UP=('127.0.0.1', 40000)

def relay(a,b):
    try:
        while True:
            d=a.recv(65536)
            if not d: break
            b.sendall(d)
    except Exception: pass
    finally:
        try: a.close()
        except: pass
        try: b.close()
        except: pass

def handle(c):
    try:
        req=b''
        while b'\r\n\r\n' not in req:
            d=c.recv(4096)
            if not d: c.close(); return
            req+=d
        line=req.split(b'\r\n',1)[0].decode('latin1')
        if not line.startswith('CONNECT'):
            c.sendall(b'HTTP/1.1 405 Method Not Allowed\r\n\r\n'); c.close(); return
        target=line.split()[1]
        host,port=target.rsplit(':',1)
        port=int(port)
        try:
            infos=socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)
            ip=infos[0][4][0]
        except Exception:
            ip=host
        up=socket.create_connection(UP, timeout=15)
        up.sendall(f'CONNECT {ip}:{port} HTTP/1.1\r\nHost: {ip}:{port}\r\n\r\n'.encode())
        resp=b''
        while b'\r\n\r\n' not in resp:
            d=up.recv(4096)
            if not d: break
            resp+=d
        if not resp.startswith(b'HTTP/1.1 200') and not resp.startswith(b'HTTP/1.0 200'):
            c.sendall(b'HTTP/1.1 502 Bad Gateway\r\n\r\n'); up.close(); c.close(); return
        c.sendall(b'HTTP/1.1 200 Connection established\r\n\r\n')
        threading.Thread(target=relay, args=(c,up), daemon=True).start()
        threading.Thread(target=relay, args=(up,c), daemon=True).start()
    except Exception as e:
        try: c.close()
        except: pass

srv=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1)
srv.bind(LISTEN); srv.listen(128)
print("v4proxy listening", LISTEN, "-> WARP", UP, flush=True)
while True:
    c,_=srv.accept()
    threading.Thread(target=handle, args=(c,), daemon=True).start()
