#!/usr/bin/env python3
"""ARTHANA server (Python 3.8+, no installs). Run: python3 server.py  ->  http://localhost:8000"""
import hashlib,hmac,json,os,re,secrets,smtplib,sqlite3,time
from email.message import EmailMessage
from http.cookies import SimpleCookie
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
ROOT=os.path.dirname(os.path.abspath(__file__));PORT=int(os.getenv('PORT','8000'))
BASE=os.getenv('BASE_URL',f'http://localhost:{PORT}');HITS={}
def db(q,*a):
    c=sqlite3.connect(os.getenv('DB',os.path.join(ROOT,'arthana.db')))
    with c: r=c.execute(q,a).fetchall()
    c.close();return r
for q in ('users(email TEXT PRIMARY KEY,salt BLOB,hash BLOB)','tokens(t TEXT PRIMARY KEY,email TEXT,kind TEXT,exp REAL)','looks(id INTEGER PRIMARY KEY,email TEXT,data TEXT)'):db('CREATE TABLE IF NOT EXISTS '+q)
kdf=lambda p,s:hashlib.scrypt(p.encode(),salt=s,n=2**14,r=8,p=1)
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
def token(email,kind,ttl):
    t=secrets.token_urlsafe(32);db('INSERT INTO tokens VALUES(?,?,?,?)',sha(t),email,kind,time.time()+ttl);return t
def owner(t,kind):
    r=db('SELECT email FROM tokens WHERE t=? AND kind=? AND exp>?',sha(t),kind,time.time());return r[0][0] if r else None
def mail(to,link):
    if not os.getenv('SMTP_HOST'):return print(f'\n[password reset for {to}] {link}\n',flush=True)
    m=EmailMessage();m['Subject']='Reset your ARTHANA password';m['From']=os.getenv('SMTP_FROM',os.getenv('SMTP_USER',''));m['To']=to;m.set_content(link)
    with smtplib.SMTP(os.getenv('SMTP_HOST'),int(os.getenv('SMTP_PORT','587'))) as s:
        s.starttls();s.login(os.getenv('SMTP_USER'),os.getenv('SMTP_PASS'));s.send_message(m)
class H(BaseHTTPRequestHandler):
    def send(self,code,body,ctype='application/json',cookie=None):
        b=body if isinstance(body,bytes) else json.dumps(body).encode()
        self.send_response(code)
        for k,v in (('Content-Type',ctype),('Content-Length',str(len(b))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY'),('Referrer-Policy','no-referrer')):self.send_header(k,v)
        if cookie is not None:
            age=604800 if cookie else 0
            self.send_header('Set-Cookie',f'sid={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age={age}'+('; Secure' if BASE.startswith('https') else ''))
        self.end_headers();self.wfile.write(b)
    def sid(self):
        c=SimpleCookie(self.headers.get('Cookie',''));return c['sid'].value if 'sid' in c else ''
    def looks(self,u):return [dict(json.loads(d),id=i) for i,d in db('SELECT id,data FROM looks WHERE email=? ORDER BY id DESC',u)]
    def do_GET(self):
        p=self.path.split('?')[0]
        if p in('/','/index.html'):
            with open(os.path.join(ROOT,'index.html'),'rb') as f:return self.send(200,f.read(),'text/html; charset=utf-8')
        m=re.fullmatch(r'/assets/([0-9a-f]{12}\.(png|jpg|webp|gif))',p)
        if m and os.path.isfile(os.path.join(ROOT,'assets',m[1])):
            with open(os.path.join(ROOT,'assets',m[1]),'rb') as f:return self.send(200,f.read(),'image/'+m[2].replace('jpg','jpeg'))
        if p=='/api/me':
            u=owner(self.sid(),'session');return self.send(200,{'email':u,'looks':self.looks(u) if u else []})
        self.send(404,{'error':'Not found'})
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0))
            if self.headers.get('X-Arthana')!='1' or not 0<n<=20000:return self.send(400,{'error':'Bad request'})
            d=json.loads(self.rfile.read(n));p=self.path;u=owner(self.sid(),'session')
            email=str(d.get('email','')).strip().lower();pw=str(d.get('password',''))
            if p in('/api/login','/api/signup','/api/forgot','/api/reset'):
                ip=self.client_address[0];h=HITS[ip]=[t for t in HITS.get(ip,[]) if t>time.time()-600]+[time.time()]
                if len(h)>20:return self.send(429,{'error':'Too many attempts. Wait ten minutes.'})
            if p in('/api/signup','/api/reset') and not 8<=len(pw)<=128:return self.send(400,{'error':'Use a password of 8 to 128 characters.'})
            if p=='/api/signup':
                if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or len(email)>254:return self.send(400,{'error':'Enter a valid email address.'})
                s=os.urandom(16)
                try:db('INSERT INTO users VALUES(?,?,?)',email,s,kdf(pw,s))
                except sqlite3.IntegrityError:return self.send(409,{'error':'That email already has an account. Log in instead.'})
                return self.send(200,{'email':email},cookie=token(email,'session',604800))
            if p=='/api/login':
                r=db('SELECT salt,hash FROM users WHERE email=?',email)
                if len(pw)>128 or not r or not hmac.compare_digest(kdf(pw,r[0][0]),r[0][1]):return self.send(401,{'error':'Email or password is incorrect.'})
                return self.send(200,{'email':email},cookie=token(email,'session',604800))
            if p=='/api/logout':
                db('DELETE FROM tokens WHERE t=?',sha(self.sid()));return self.send(200,{},cookie='')
            if p=='/api/forgot':
                if db('SELECT 1 FROM users WHERE email=?',email):mail(email,f"{BASE}/#reset={token(email,'reset',1800)}")
                return self.send(200,{'message':'If that account exists, a reset link has been sent. No email service set up? It is in the server terminal.'})
            if p=='/api/reset':
                e=owner(str(d.get('token','')),'reset')
                if not e:return self.send(400,{'error':'This reset link has expired. Request a new one.'})
                s=os.urandom(16);db('UPDATE users SET salt=?,hash=? WHERE email=?',s,kdf(pw,s),e);db('DELETE FROM tokens WHERE email=?',e)
                return self.send(200,{'message':'Password changed. Log in with the new one.'})
            if not u:return self.send(401,{'error':'Log in first.'})
            if p=='/api/looks':
                if len(self.looks(u))>=50:return self.send(400,{'error':'You have 50 saved looks. Delete one first.'})
                db('INSERT INTO looks(email,data) VALUES(?,?)',u,json.dumps(d.get('look',{})))
            elif p=='/api/looks/delete':db('DELETE FROM looks WHERE id=? AND email=?',d.get('id'),u)
            else:return self.send(404,{'error':'Not found'})
            self.send(200,{'looks':self.looks(u)})
        except Exception as ex:
            print('error:',ex);self.send(500,{'error':'Something went wrong. Try again.'})
if __name__=='__main__':
    print('ARTHANA on',BASE);ThreadingHTTPServer((os.getenv('HOST','127.0.0.1'),PORT),H).serve_forever()
