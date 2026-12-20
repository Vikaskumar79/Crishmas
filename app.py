"""Personalized immutable wishes; browser runs original Pygame engine."""
from flask import Flask, render_template, request, redirect, url_for, abort, send_from_directory, make_response
from pathlib import Path
import json, secrets, sqlite3, os, re

ROOT=Path(__file__).resolve().parent
DEFAULTS=json.loads((ROOT/'engine/data/wishes.json').read_text())
FIELDS={'sender':40,'recipient':40,'memory':600,'wish':600,'letter':1200}

def create_app(database=None):
    app=Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=16384, DATABASE=str(database or os.environ.get('CHRISTMAS_DB',ROOT/'instance/wishes.sqlite3')))
    def db():
        path=Path(app.config['DATABASE']); path.parent.mkdir(parents=True,exist_ok=True)
        con=sqlite3.connect(path,timeout=10)
        con.execute('CREATE TABLE IF NOT EXISTS wishes (id TEXT PRIMARY KEY, payload TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
        return con
    def get_wish(token):
        if not re.fullmatch(r'[A-Za-z0-9_-]{22}',token): abort(404)
        with db() as con: row=con.execute('SELECT payload FROM wishes WHERE id=?',(token,)).fetchone()
        if row is None: abort(404)
        return json.loads(row[0])
    @app.after_request
    def headers(response):
        response.headers['Referrer-Policy']='no-referrer'
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['X-Robots-Tag']='noindex, nofollow'
        if not request.path.startswith('/game/') and not request.path.startswith('/static/'):
            response.headers['Cache-Control']='no-store'
        return response
    @app.route('/',methods=['GET','POST'])
    def index():
        if request.method=='GET': return render_template('create.html',values=DEFAULTS,limits=FIELDS,error='')
        values={k:request.form.get(k,'').strip() for k in FIELDS}
        if any(not v or len(v)>FIELDS[k] or '\x00' in v for k,v in values.items()):
            return render_template('create.html',values=values,limits=FIELDS,error='Fill every field within its character limit.'),400
        token=secrets.token_urlsafe(16)
        with db() as con: con.execute('INSERT INTO wishes(id,payload) VALUES (?,?)',(token,json.dumps(values,ensure_ascii=False)))
        return redirect(url_for('created',token=token),303)
    @app.get('/created/<token>')
    def created(token): return render_template('created.html',wish=get_wish(token),token=token)
    @app.get('/w/<token>')
    def play(token):
        return render_template('play.html',wish=get_wish(token),token=token)
    @app.get('/new/<token>')
    def new(token):
        old=get_wish(token); old['sender']=old['recipient']; old['recipient']=''
        return render_template('create.html',values=old,limits=FIELDS,error='')
    @app.get('/game/<path:name>')
    def game_files(name): return send_from_directory(ROOT/'web',name)
    return app
app=create_app()
if __name__=='__main__': app.run(port=8000)
