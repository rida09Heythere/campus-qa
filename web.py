"""Demo screen: python web.py, then open http://localhost:8501 (no internet needed)."""
import json, os, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ.setdefault("MODE", "hybrid")
os.environ.setdefault("MODEL", "qwen2.5:0.5b")
import app, better

PAGE = r"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Ask the curriculum</title>
<style>
*{box-sizing:border-box;margin:0}
body{font:16px/1.55 system-ui,sans-serif;color:#182230;background:#e9edf3;height:100vh;display:flex;flex-direction:column}
header{background:#102a4c;color:#fff;padding:14px 24px;display:flex;justify-content:space-between;align-items:center}
h1{font:600 22px Georgia,serif}
#net{font-size:14px;border:1px solid #ffffff66;border-radius:20px;padding:4px 14px}
#net.off{background:#f4c542;border-color:#f4c542;color:#102a4c;font-weight:600}
main{flex:1;display:grid;grid-template-columns:minmax(340px,44%) 1fr;min-height:0}
section{display:flex;flex-direction:column;background:#fff;min-height:0}
#chat{flex:1;overflow:auto;padding:24px}
h2{font:600 26px/1.25 Georgia,serif;margin-bottom:6px}
.muted{color:#5d6a7e;font-size:14px}
.example{display:block;width:100%;text-align:left;background:#fff;border:0;border-bottom:1px solid #dde3ec;padding:13px 2px;font:inherit;cursor:pointer;color:#14406b}
.example:hover{background:#f3f6fa}
.q{background:#102a4c;color:#fff;border-radius:16px 16px 2px 16px;padding:10px 16px;margin:18px 0 10px auto;width:fit-content;max-width:88%}
.a{white-space:pre-wrap;border-left:4px solid #f4c542;padding:2px 0 2px 14px}
.pg{font:600 14px system-ui;border:1px solid #14406b;color:#14406b;background:#fff;border-radius:6px;padding:4px 12px;margin:8px 8px 0 0;cursor:pointer}
.pg.on{background:#14406b;color:#fff}
.bar{display:flex;gap:10px;padding:14px 24px;border-top:1px solid #dde3ec}
input{flex:1;font:inherit;padding:12px 14px;border:1px solid #b9c3d3;border-radius:8px}
#go{font:600 16px system-ui;background:#14406b;color:#fff;border:0;border-radius:8px;padding:0 24px;cursor:pointer}
button:disabled{opacity:.5;cursor:wait}
:focus-visible{outline:3px solid #f4c542}
iframe{border:0;width:100%;height:100%}
@media(max-width:760px){main{grid-template-columns:1fr}#doc{display:none}}
</style>
<header><h1>Ask the curriculum</h1><span id="net"></span></header>
<main>
<section>
 <div id="chat">
  <h2>What do you want to know about the AI and Data Science programme?</h2>
  <p class="muted">Answers come from the 157-page curriculum. Check them against the page shown beside them.</p>
  <div id="examples" style="margin-top:14px"></div>
 </div>
 <form class="bar"><input id="box" placeholder="Type your question" autocomplete="off"><button id="go">Ask</button></form>
</section>
<div id="doc"><iframe id="pdf" src="/document.pdf#page=1" title="Source page"></iframe></div>
</main>
<script>
const $=id=>document.getElementById(id);
function el(tag,cls,text){const e=document.createElement(tag);e.className=cls;e.textContent=text;return e}
function net(){const n=$('net');n.textContent=navigator.onLine?'Running on this laptop':'Wi-Fi off. Still working';n.className=navigator.onLine?'':'off'}
addEventListener('online',net);addEventListener('offline',net);net();
function show(page){const f=document.createElement('iframe');f.id='pdf';f.title='Source page';f.src='/document.pdf?p='+page+'#page='+page;$('pdf').replaceWith(f)}
async function ask(q){
 if(!q.trim()||$('go').disabled)return;
 $('go').disabled=true;$('box').value='';
 const chat=$('chat');chat.append(el('div','q',q));
 const a=el('div','a','Searching the document…'),t=Date.now();chat.append(a);chat.scrollTop=chat.scrollHeight;
 const timer=setInterval(()=>a.textContent='Writing the answer… '+Math.round((Date.now()-t)/1000)+' s',1000);
 try{
  const r=await (await fetch('/ask',{method:'POST',body:q})).json();
  clearInterval(timer);a.textContent=r.answer;
  const row=document.createElement('div');
  r.pages.forEach((p,i)=>{const b=el('button','pg','Page '+p);b.onclick=()=>{row.querySelectorAll('.pg').forEach(x=>x.classList.remove('on'));b.classList.add('on');show(p)};row.append(b);if(!i)b.click()});
  chat.append(row,el('p','muted','Answered in '+r.seconds+' seconds. It can be wrong, so check the page.'));
 }catch(e){clearInterval(timer);a.textContent='No answer came back. Check the Terminal, then ask again.'}
 $('go').disabled=false;chat.scrollTop=chat.scrollHeight;
}
document.querySelector('form').onsubmit=e=>{e.preventDefault();ask($('box').value)};
["What are the practicals in Workshop Manufacturing Practices in semester 2?",
 "What are the experiments in Chemistry in semester 2?",
 "What is the hostel fee?"].forEach(q=>{const b=el('button','example',q);b.type='button';b.onclick=()=>ask(q);$('examples').append(b)});
</script></html>"""

lock = threading.Lock()
docs = []

class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            self.send(PAGE.encode(), "text/html; charset=utf-8")
        elif path == "/document.pdf":
            with open("document.pdf", "rb") as f:
                self.send(f.read(), "application/pdf")
        else:
            self.send_error(404)

    def do_POST(self):
        q = self.rfile.read(int(self.headers["Content-Length"])).decode()
        with lock:
            out, hits, secs = app.answer(q, docs)
        pages = list(dict.fromkeys(h["page"] for h in hits))
        self.send(json.dumps({"answer": out, "pages": pages, "seconds": round(secs)}).encode(), "application/json")

if __name__ == "__main__":
    print("Reading the document...", flush=True)
    docs = better.load()
    print("Ready: open http://localhost:8501", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8501), Handler).serve_forever()
