"""The same test with PostgreSQL 16.

  python3 postgres_server.py RESULT.json table_renamed:31 deadlock:31 nothing:31 ...

Needs PostgreSQL 16, psycopg2 and root. It makes its own server in WORK_DIR on port 5544."""
import subprocess,time,os,sys,random,json,threading,psycopg2
import judge as nginx
B=os.path.abspath(os.environ.get('WORK_DIR','work')); D=B+'/pgdata'; BIN=os.environ.get('PGBIN','/usr/lib/postgresql/16/bin/'); P=5544; LOG=B+'/pg.log'
def su(*a,**k): return subprocess.run(['su','postgres','-s','/bin/bash','-c',' '.join(a)],capture_output=True,text=True,**k)
if not os.path.exists(D):
    os.makedirs(B,exist_ok=True); subprocess.run(['chown','postgres',B])
    su(BIN+'initdb','-D',D,'-A','trust','--no-sync')
    open(D+'/postgresql.conf','a').write(f"\nport={P}\nunix_socket_directories='/tmp'\nlog_statement=all\nlog_duration=on\nmax_connections=60\nfsync=off\nlog_connections=on\nlog_disconnections=on\ndeadlock_timeout=100ms\nlog_lock_waits=on\nlog_line_prefix='%m [%p] %u@%d '\n")
    open(D+'/pg_hba.conf','w').write('local all locked scram-sha-256\nlocal all all trust\nhost all locked 127.0.0.1/32 scram-sha-256\nhost all all 127.0.0.1/32 trust\n')
def con(user='postgres',db='postgres',**k): c=psycopg2.connect(host='127.0.0.1',port=P,user=user,dbname=db,**k); c.autocommit=True; return c
def start():
    if os.path.exists(LOG): os.remove(LOG)
    r=su(BIN+'pg_ctl','-D',D,'-l',LOG,'-w','start'); assert 'started' in r.stdout,r.stdout+r.stderr
def stop(): su(BIN+'pg_ctl','-D',D,'-m','fast','-w','stop')
def app(stop_,r):
    c=None
    while not stop_[0]:
        try:
            if c is None: c=con()
            q=c.cursor(); i=r.randint(1,9999); x=r.random()
            if x<.5: q.execute('select total from orders where id=%s',(i,))
            elif x<.8: q.execute('update orders set total=total+1 where id=%s',(i,))
            elif x<.95: q.execute("select name from customers where id=%s",(i%500,))
            else: q.execute("insert into events(kind) values('view')")
        except psycopg2.OperationalError: c=None; time.sleep(.02)
        except psycopg2.Error: pass
def heart(stop_,beat):
    c=None
    while not stop_[0]:
        if beat[0]:
            try:
                if c is None: c=con()
                c.cursor().execute('select 1 as still_here')
            except psycopg2.Error: c=None
        time.sleep(.02)
def fault(kind,dur,beat):
    c=con() if kind not in('backend_killed','wrong_password','too_many_connections') else None
    if kind=='table_renamed': c.cursor().execute('alter table orders rename to orders_old'); time.sleep(dur); c.cursor().execute('alter table orders_old rename to orders')
    elif kind=='deadlock':
        a,b=con(),con(); a.autocommit=b.autocommit=False; A,B=a.cursor(),b.cursor()
        A.execute('update customers set name=name where id=1'); B.execute('update customers set name=name where id=2')
        t=threading.Thread(target=lambda:ex(A,'update customers set name=name where id=2')); t.start(); ex(B,'update customers set name=name where id=1'); t.join(); a.close(); b.close()
    elif kind=='backend_killed':
        pid=subprocess.run("pgrep -f 'postgres: postgres postgres 127' | head -1",shell=True,capture_output=True,text=True).stdout.strip(); os.kill(int(pid),9); time.sleep(.6)
    elif kind=='too_many_connections':
        cs=[]
        for _ in range(90):
            try: cs.append(con())
            except psycopg2.Error: pass
        for x in cs: x.close()
    elif kind=='wrong_password':
        for _ in range(25): 
            try: con('locked',password='no')
            except psycopg2.Error: pass
    elif kind=='slow_report': c.cursor().execute("set work_mem='64kB'"); c.cursor().execute("set log_temp_files=0"); [c.cursor().execute('select count(*) from (select * from generate_series(1,60000) g order by g desc) x') for _ in range(6)]
    elif kind=='heartbeat_stops': beat[0]=False
def ex(c,s):
    try: c.execute(s)
    except psycopg2.Error: pass
def run(kind,seed):
    R=random.Random(seed); start(); c=con(); q=c.cursor()
    for s in ('drop table if exists orders,orders_old,customers,events','create table orders as select g id,g*3 total from generate_series(1,9999) g','create index on orders(id)',"create table customers as select g id,'c'||g as name from generate_series(0,500) g",'create table events(id serial,kind text)'): q.execute(s)
    ex(q,"create role locked login password 'x'"); c.close()
    sd=[False]; beat=[True]; ts=[threading.Thread(target=app,args=(sd,random.Random(seed*10+i))) for i in range(6)]+[threading.Thread(target=heart,args=(sd,beat))]; [t.start() for t in ts]
    T=6; time.sleep(R.uniform(.35,.6)*T); a=b=None
    if kind!='nothing': a=os.path.getsize(LOG); fault(kind,R.uniform(.05,.1)*T,beat); time.sleep(.05); b=os.path.getsize(LOG)
    time.sleep(.4*T); sd[0]=True; [t.join() for t in ts]
    if kind=='heartbeat_stops': b=os.path.getsize(LOG)
    stop(); return dict(name=f'pg_{kind}_{seed}',log=LOG,a=a,b=b)
if __name__=='__main__':
    out=[]
    for j in sys.argv[2:]:
        k,s=j.split(':'); g=run(k,int(s)); v=nginx.judge(g); out.append(v)
        print(v['name'],'rank',v['found'],'extra',v['extra'],'lines',v['lines'],'truth',v.get('truth'),'said',v['inc'],flush=True); json.dump(out,open(sys.argv[1],'w'))
