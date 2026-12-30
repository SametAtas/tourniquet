"""Make an nginx server fail, run tourniquet on its log, and compare the report with what was done to the server.

  python3 judge.py RESULT.json payments_down:31:info page_deleted:31:debug nothing:31:info ...

Needs nginx, wrk and tourniquet on the PATH, and root, because it kills workers and changes file rights.
A failure counts as named when an incident overlaps the stretch of the log in which the server was broken,
plus or minus 1%. Any other incident in the report is counted as extra."""
import nginx_server as R,subprocess,json,sys,os,re,mmap
def newlines(path,end):
    n=0
    with open(path,'rb') as f:
        left=end
        while left>0:
            b=f.read(min(left,1<<24)); n+=b.count(b'\n'); left-=len(b)
            if not b: break
    return n
def series(g,o,binary):
    '''When the strongest kind of the first incident came, stretch by stretch, for the picture. A calm log: any common line.'''
    total=int(o.split(' line')[0].replace(',','')); rows=[]
    part=o.split('\nincident 1')[1].split('\nincident 2')[0].split('\nother rare')[0] if '\nincident 1' in o else ''
    for m in re.finditer(r'^ +([\d,]+)  +(?:x([\d,]*\d)(?:, usually ([\d,]*\d))?)? *(.*)$',part,re.M):
        n=lambda x:int(x.replace(',','')) if x else None
        c,u=n(m[2]),n(m[3]); c=1 if c is None else c; rows.append((abs(c-(u or 0)),n(m[1]),c,u,m[4][:160]))
    rows=[(d,-l,c,u,t) for d,l,c,u,t in rows]; line=-max(rows)[1] if rows else total//2
    k=subprocess.run([binary,'-k',str(line),'-n','100000',g['log']],capture_output=True).stdout.decode('utf8','replace')
    hits=[(int(a.replace(',','')),int(c.replace(',',''))) for a,c in re.findall(r'^ +([\d,]+)  x([\d,]+)',k,re.M)]
    # a status that changed: count its own lines, not all lines of the kind
    if rows and max(rows)[2] and (m:=re.search(r'("(?:GET|POST) .*?") (\d{3}) ',max(rows)[4])):
        rx=re.compile(re.sub(r'\d+',r'\\d+',re.escape(m[1])).encode()+b' '+m[2].encode()+b' '); size=os.path.getsize(g['log']); step=size//256+1; hits=[]; n0=0
        with open(g['log'],'rb') as f:
            tail=b''
            for i in range(256):
                b=tail+f.read(step); cut=b.rfind(b'\n')+1; tail=b[cut:]; b=b[:cut]; c=len(rx.findall(b)); hits+=[(n0+1,c)] if c else []; n0+=b.count(b'\n')
    return dict(line=line,hits=hits,top=(line,)+max(rows)[2:] if rows else None)
def judge(g,binary='tourniquet'):
    o=subprocess.run([binary,g['log']],capture_output=True).stdout.decode('utf8','replace')
    inc=[(int(a.replace(',','')),int((b or a).replace(',',''))) for a,b in re.findall(r'^incident \d+  lines? ([\d,]+)(?: to ([\d,]+))?,',o,re.M)]
    total=int(o.split(' line')[0].replace(',',''))
    if g['a'] is None: return dict(name=g['name'],found=None,extra=len(inc),lines=total,inc=inc,out=o,series=series(g,o,binary))
    a,b=newlines(g['log'],g['a'])+1,newlines(g['log'],g['b'])+1; slack=total//100
    hit=[i for i,(x,y) in enumerate(inc) if x<=b+slack and y>=a and x>=a-slack]
    return dict(name=g['name'],found=(hit[0]+1 if hit else 0),extra=len(inc)-len(hit),truth=(a,b),lines=total,inc=inc,out=o,series=series(g,o,binary))
if __name__=='__main__':
    out=[]; R.pages()
    for j in sys.argv[2:]:
        k,s,lv=j.split(':'); g=R.run(k,int(s),level=lv); v=judge(g); out.append(v); os.remove(g['log'])
        print(v['name'],'found at rank',v['found'],'extra',v['extra'],'lines',v['lines'],'truth',v.get('truth'),'said',v['inc'],flush=True)
        json.dump(out,open(sys.argv[1],'w'))
