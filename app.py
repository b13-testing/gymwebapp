import os, sqlite3, json, urllib.request, urllib.parse, secrets, datetime
from flask import Flask, request, jsonify, send_from_directory, g
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
app=Flask(__name__,static_folder='../web',static_url_path='')
DB=os.getenv('DATABASE_PATH','fitness.db')
def db():
 if 'db' not in g:
  g.db=sqlite3.connect(DB,timeout=15); g.db.row_factory=sqlite3.Row
  g.db.executescript('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,password TEXT); CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,uid INTEGER,expires TEXT); CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,uid INTEGER,kind TEXT,day TEXT,data TEXT); CREATE INDEX IF NOT EXISTS records_owner ON records(uid,kind,day);')
 return g.db
@app.teardown_appcontext
def close(e):
 if 'db' in g:g.db.close()
@app.after_request
def headers(r):
 origin=request.headers.get('Origin',''); allowed=os.getenv('ALLOWED_ORIGINS','capacitor://localhost,http://localhost,https://localhost').split(',')
 if origin in allowed:r.headers['Access-Control-Allow-Origin']=origin;r.headers['Vary']='Origin';r.headers['Access-Control-Allow-Headers']='Authorization, Content-Type';r.headers['Access-Control-Allow-Methods']='GET, POST, DELETE, OPTIONS'
 r.headers['X-Content-Type-Options']='nosniff';return r
@app.get('/')
def index():return send_from_directory(app.static_folder,'index.html')
@app.post('/api/auth/<mode>')
def auth(mode):
 x=request.get_json();
 if not isinstance(x,dict):return jsonify(error='Expected object'),400
 email=str(x.get('email','')).strip().lower();pw=str(x.get('password',''))
 if '@' not in email or not 10<=len(pw)<=256:return jsonify(error='Valid email and password of 10–256 characters required'),400
 c=db()
 if mode=='register':
  try:c.execute('INSERT INTO users(email,password) VALUES(?,?)',(email,generate_password_hash(pw)));c.commit()
  except sqlite3.IntegrityError:return jsonify(error='Account already exists'),409
 elif mode!='login':return jsonify(error='Unknown action'),404
 u=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
 if not u or not check_password_hash(u['password'],pw):return jsonify(error='Invalid credentials'),401
 token=secrets.token_urlsafe(32);c.execute('INSERT INTO sessions VALUES(?,?,?)',(token,u['id'],(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=30)).isoformat()));c.commit();return jsonify(token=token)
def secured(f):
 @wraps(f)
 def inner(*a,**kw):
  t=request.headers.get('Authorization','').removeprefix('Bearer ');u=db().execute('SELECT uid FROM sessions WHERE token=? AND expires>?',(t,datetime.datetime.now(datetime.timezone.utc).isoformat())).fetchone()
  if not u:return jsonify(error='Sign in required'),401
  g.uid=u['uid'];g.token=t;return f(*a,**kw)
 return inner
@app.post('/api/logout')
@secured
def logout():db().execute('DELETE FROM sessions WHERE token=?',(g.token,));db().commit();return jsonify(ok=True)
@app.delete('/api/account')
@secured
def delete_account():
 c=db()
 for table,col in [('records','uid'),('sessions','uid'),('users','id')]:c.execute(f'DELETE FROM {table} WHERE {col}=?',(g.uid,))
 c.commit();return jsonify(ok=True)
def validate_record(kind,d):
 import math
 def number(k,lo,hi,optional=False):
  v=d.get(k)
  if optional and v is None:return
  if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
 def text(k,limit=200):
  if not isinstance(d.get(k),str) or not d[k].strip() or len(d[k])>limit:raise ValueError(k)
 if kind in ('food','recipe'):
  number('kcal',0,100000)
  for k in ('protein','carbs','fat','fiber'):number(k,0,10000,True)
 elif kind=='workout':
  text('exercise');number('kg',0,2000);number('reps',1,100)
  if int(d['reps'])!=d['reps']:raise ValueError('reps')
 elif kind=='weight':number('kg',1,700)
 elif kind=='goal':number('kcal',1,20000)
 elif kind=='program':text('name');text('schedule',20000)
@app.route('/api/records/<kind>',methods=['GET','POST'])
@secured
def records(kind):
 if kind not in ['food','workout','weight','goal','program','recipe']:return jsonify(error='Unknown record type'),404
 c=db()
 if request.method=='POST':
  x=request.get_json();
  if not isinstance(x,dict) or not isinstance(x.get('data'),dict):return jsonify(error='Expected record object'),400
  day=datetime.date.fromisoformat(x['day']).isoformat();data=x['data'];validate_record(kind,data);c.execute('INSERT INTO records(uid,kind,day,data) VALUES(?,?,?,?)',(g.uid,kind,day,json.dumps(data)));c.commit();return jsonify(ok=True)
 return jsonify([dict(id=r['id'],day=r['day'],data=json.loads(r['data'])) for r in c.execute('SELECT * FROM records WHERE uid=? AND kind=? ORDER BY day DESC,id DESC',(g.uid,kind))])
@app.delete('/api/records/<int:rid>')
@secured
def remove(rid):db().execute('DELETE FROM records WHERE id=? AND uid=?',(rid,g.uid));db().commit();return jsonify(ok=True)
@app.get('/api/foods')
@secured
def foods():
 key=os.getenv('USDA_API_KEY');q=request.args.get('q','').strip()
 if not key:return jsonify(error='Server requires USDA_API_KEY'),503
 if not q:return jsonify([])
 try:
  params=urllib.parse.urlencode({'api_key':key,'query':q,'pageSize':100,'dataType':'Foundation,SR Legacy,Survey (FNDDS),Branded'})
  with urllib.request.urlopen('https://api.nal.usda.gov/fdc/v1/foods/search?'+params,timeout=15) as r: rows=json.load(r).get('foods',[])
 except Exception:return jsonify(error='USDA service unavailable'),502
 groups={}
 for f in rows:
  # Exact normalized description, source type and brand only; never merge preparation variants.
  k=(' '.join(f.get('description','').casefold().split()),f.get('dataType'),f.get('brandOwner',''),f.get('gtinUpc',''))
  if k not in groups or (f.get('publishedDate',''),f['fdcId'])>(groups[k].get('publishedDate',''),groups[k]['fdcId']):groups[k]=f
 out=[]
 for f in groups.values():
  n={str(a.get('nutrientId')):a.get('value',0) for a in f.get('foodNutrients',[])}
  out.append(dict(name=f['description'],id=f['fdcId'],date=f.get('publishedDate'),source=f.get('dataType'),kcal=n.get('1008',n.get('2048',n.get('2047'))),protein=n.get('1003'),carbs=n.get('1005'),fat=n.get('1004'),fiber=n.get('1079'),nutrients=f.get('foodNutrients',[])))
 return jsonify(out)
@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
def bad(e):return jsonify(error='Invalid input'),400
app.config['MAX_CONTENT_LENGTH']=1024*1024
@app.get('/health')
def health():
 db().execute('SELECT 1').fetchone()
 return jsonify(ok=True)
if __name__=='__main__':app.run(port=8000)
