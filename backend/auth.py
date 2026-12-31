import base64, hashlib, hmac, os, secrets, sqlite3, time
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "users.sqlite3"
ITERATIONS = 310000
TTL = 7 * 24 * 60 * 60

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL, salt BLOB NOT NULL, digest BLOB NOT NULL, created INTEGER NOT NULL)")
    c.commit(); return c

def create_user(username,password):
    username=username.strip().lower()
    if not 3<=len(username)<=32 or not username.replace("_","").replace("-","").isalnum():
        raise ValueError("Username must be 3–32 letters, numbers, _ or -.")
    if not 12<=len(password)<=128: raise ValueError("Password must be 12–128 characters.")
    salt=secrets.token_bytes(16); digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt,ITERATIONS); uid=secrets.token_urlsafe(18)
    try:
        with connect() as c: c.execute("INSERT INTO users VALUES (?,?,?,?,?)",(uid,username,salt,digest,int(time.time())))
    except sqlite3.IntegrityError: raise ValueError("That username is already registered.")
    return {"id":uid,"username":username}

def verify_user(username,password):
    with connect() as c: row=c.execute("SELECT * FROM users WHERE username=?",(username.strip().lower(),)).fetchone()
    if not row: return None
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),row["salt"],ITERATIONS)
    return {"id":row["id"],"username":row["username"]} if hmac.compare_digest(digest,row["digest"]) else None

def secret():
    s=os.getenv("JATAYU_SESSION_SECRET","")
    if len(s)<32: raise RuntimeError("Set JATAYU_SESSION_SECRET to a random value of at least 32 characters.")
    return s.encode()

def issue_session(uid):
    payload=f"{uid}.{int(time.time())+TTL}"
    data=base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")
    sig=hmac.new(secret(),data.encode(),hashlib.sha256).hexdigest()
    return data+"."+sig

def read_session(token):
    try:
        data,sig=token.rsplit(".",1); expected=hmac.new(secret(),data.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig,expected): return None
        raw=base64.urlsafe_b64decode(data+"="*(-len(data)%4)).decode()
        uid,expiry=raw.rsplit(".",1)
        return uid if int(expiry)>=int(time.time()) else None
    except Exception: return None
