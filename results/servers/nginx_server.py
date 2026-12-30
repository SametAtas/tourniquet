"""Make an nginx server under load fail in one known way, and record where in the log it happened."""
import subprocess,time,os,sys,random,json,threading,http.client,signal,shutil
B=os.path.abspath(os.environ.get('WORK_DIR','work'))   # logs, pages and settings go here
HERE=os.path.dirname(os.path.abspath(__file__))
def conf(name,level):
    T=f'{B}/tmp'; os.makedirs(T,exist_ok=True)
    tmp=lambda k:' '.join(f'{x}_temp_path {T}/{k}{x};' for x in('client_body','proxy','fastcgi','uwsgi','scgi'))
    open(f'{B}/main.conf','w').write(f'''user nobody nogroup; worker_processes 2; daemon on; pid {B}/main.pid; error_log {B}/logs/{name}.log {level}; events {{ worker_connections 1024; }}
http {{ include /etc/nginx/mime.types; log_format plain '$remote_addr - - [$time_local] "$request" $status $body_bytes_sent $request_time'; access_log {('off' if level=='debug' else f'{B}/logs/{name}.log plain')}; gzip on; gzip_types application/json application/javascript; keepalive_requests 200; client_max_body_size 64k; {tmp('m')}
 upstream api {{ server 127.0.0.1:8081; keepalive 8; }} upstream payments {{ server 127.0.0.1:8082 max_fails=0; keepalive 4; }}
 server {{ listen 127.0.0.1:8080; root {B}/www; proxy_read_timeout 100ms; proxy_connect_timeout 100ms;
  location / {{ try_files $uri =404; }} location /api/ {{ proxy_pass http://api; proxy_http_version 1.1; proxy_set_header Connection ""; }} location /api/checkout {{ proxy_pass http://payments; proxy_http_version 1.1; proxy_set_header Connection ""; }} }} }}''')
    for k,p,body in (('api',8081,'{"ok":true,"items":[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]}'),('pay',8082,'{"paid":true}')):
        open(f'{B}/{k}.conf','w').write(f'''worker_processes 1; daemon on; pid {B}/{k}.pid; error_log /dev/null crit; events {{ worker_connections 1024; }} http {{ access_log off; {tmp(k)} server {{ listen 127.0.0.1:{p}; default_type application/json; location / {{ return 200 '{body}'; }} }} }}''')
ng=lambda k,*a: subprocess.run(['nginx','-c',f'{B}/{k}.conf',*a],check=False,capture_output=True,text=True)
pid=lambda k:int(open(f'{B}/{k}.pid').read())
kids=lambda p:[int(x) for x in subprocess.run(['pgrep','-P',str(p)],capture_output=True,text=True).stdout.split()]
def post(n):
    for _ in range(n):
        try: c=http.client.HTTPConnection('127.0.0.1',8080,timeout=1); c.request('POST','/api/users/7',body=b'x'*70000); c.getresponse().read(); c.close()
        except OSError: pass
def fault(kind,dur):
    if kind=='payments_down': ng('pay','-s','stop'); time.sleep(dur); ng('pay')
    elif kind=='api_hangs': w=kids(pid('api')); [os.kill(x,signal.SIGSTOP) for x in w]; time.sleep(dur); [os.kill(x,signal.SIGCONT) for x in w]
    elif kind=='images_unreadable': os.chmod(f'{B}/www/img',0o700); time.sleep(dur); os.chmod(f'{B}/www/img',0o755)
    elif kind=='worker_killed': os.kill(kids(pid('main'))[0],signal.SIGKILL); time.sleep(.05)
    elif kind=='bodies_too_big': post(150)
    elif kind=='page_deleted': os.rename(f'{B}/www/page7.html',f'{B}/www/gone'); time.sleep(dur); os.rename(f'{B}/www/gone',f'{B}/www/page7.html')
    elif kind=='api_500':
        c=open(f'{B}/api.conf').read(); open(f'{B}/api.conf','w').write(c.replace('return 200','return 500')); ng('api','-s','reload'); time.sleep(dur); open(f'{B}/api.conf','w').write(c); ng('api','-s','reload')
    elif kind=='page_is_a_folder': os.rename(f'{B}/www/page9.html',f'{B}/www/gone9'); os.mkdir(f'{B}/www/page9.html'); time.sleep(dur); os.rmdir(f'{B}/www/page9.html'); os.rename(f'{B}/www/gone9',f'{B}/www/page9.html')
    elif kind=='clients_give_up':
        import socket
        for _ in range(200):
            x=socket.create_connection(('127.0.0.1',8080)); x.sendall(b'GET /api/users/1 HTTP/1.1\r\nHost: a\r\n'); x.close()
    elif kind=='heartbeat_stops': global beat; beat=False
    elif kind=='one_bad_checkout': ng('pay','-s','stop'); time.sleep(.004); ng('pay')
def pages():
    """The site it serves: 40 pages, 60 pictures, one script, one health page."""
    r=random.Random(1); os.makedirs(f'{B}/www/img',exist_ok=True); os.makedirs(f'{B}/logs',exist_ok=True)
    for i in range(40): open(f'{B}/www/page{i}.html','w').write(f'<h1>page {i}</h1>'+'<p>text</p>'*r.randint(20,400))
    for i in range(60): open(f'{B}/www/img/p{i}.png','wb').write(r.randbytes(r.randint(500,9000)))
    open(f'{B}/www/app.js','w').write('console.log(1);'*800); open(f'{B}/www/health','w').write('ok')
def run(kind,seed,secs=4,level='debug'):
    global beat; random.seed(seed); name=f'{kind}_{level}_{seed}'; L=f'{B}/logs/{name}.log'; 
    if os.path.exists(L): os.remove(L)
    for k in('main','api','pay'): ng(k,'-s','stop')
    time.sleep(.2); os.chmod(f'{B}/www',0o755); conf(name,level); ng('api'); ng('pay'); r=ng('main'); time.sleep(.2)
    assert not r.stderr or 'emerg' not in r.stderr,r.stderr
    beat=True; stop=[False]
    def hb():
        while not stop[0]:
            if beat:
                try: c=http.client.HTTPConnection('127.0.0.1',8080,timeout=1); c.request('GET','/health',headers={'User-Agent':'heartbeat'}); c.getresponse().read(); c.close()
                except OSError: pass
            time.sleep(.01)
    th=threading.Thread(target=hb); th.start()
    w=subprocess.Popen(['wrk','-t2','-c16',f'-d{secs}s','-s',f'{HERE}/mix.lua','http://127.0.0.1:8080'],stdout=subprocess.PIPE,text=True)
    time.sleep(random.uniform(.35,.65)*secs); dur=random.uniform(.05,.12)*secs; a=b=None
    if kind!='nothing': a=os.path.getsize(L); fault(kind,dur); b=os.path.getsize(L)
    w.wait(); stop[0]=True; th.join(); end=os.path.getsize(L)
    if kind=='heartbeat_stops': b=end
    for k in('main','api','pay'): ng(k,'-s','quit')
    time.sleep(.4); return dict(name=name,log=L,kind=kind,a=a,b=b,size=os.path.getsize(L))
