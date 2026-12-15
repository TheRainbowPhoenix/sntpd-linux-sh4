#!/usr/bin/env python3
"""Real UDP query; wrong origin, invalid stratum and timeout must fail.
Never modify the host's clock."""
import socket,struct,subprocess,sys,threading,time
exe=sys.argv[1]
def exchange(kind):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1",0))
        sock.settimeout(12)
        port=sock.getsockname()[1]
        def serve():
            req,addr=sock.recvfrom(1024)
            assert len(req)==48
            if kind=="timeout":return
            sec=int(time.time())+2208988800
            stamp=struct.pack("!II",sec&0xffffffff,0x10000000)
            res=bytearray(48)
            res[0]=0x24;res[1]=2
            res[12:16]=b"TEST"
            res[16:24]=stamp
            res[24:32]=req[40:48] if kind!="origin" else b"\xff"*8
            res[32:40]=res[40:48]=stamp
            if kind=="stratum":res[1]=16
            if kind=="kod":res[1]=0
            if kind=="short":res=res[:24]
            sock.sendto(res,addr)
        worker=threading.Thread(target=serve,daemon=True);worker.start()
        p=subprocess.run([exe,"--query",f"127.0.0.1:{port}"],capture_output=True,text=True,timeout=15)
        worker.join(timeout=1)
        assert (p.returncode==0)==(kind=="valid"),(kind,p.returncode,p.stdout,p.stderr)
        assert ("SNTP QUERY OK" in p.stderr+p.stdout)==(kind=="valid")
        print(kind,"PASS",flush=True)
for kind in ("valid","origin","stratum","kod","short","timeout"):exchange(kind)
