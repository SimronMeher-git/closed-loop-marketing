import http from 'node:http';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {readFile,writeFile,mkdir,readdir} from 'node:fs/promises';
import {createSession,view,execute,review,presets,operatorPrompt,runAutonomous,confirmObjective,commentaryCatalog,holdCatalog} from './agent.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const sessions=new Map();
const port=Number(process.env.ADVISOR_PORT||8765);
const model=process.env.OLLAMA_MODEL||'qwen2.5:7b';
const root=process.env.PORTFOLIO_ROOT?path.resolve(process.env.PORTFOLIO_ROOT):null;
const output=process.env.ADVISOR_EVIDENCE_DIR||path.join(here,'evidence','live');
await mkdir(output,{recursive:true});
for(const f of await readdir(output)){
 if(!/^[a-f0-9-]+\.json$/.test(f))continue;
 try{const saved=JSON.parse(await readFile(path.join(output,f),'utf8'));
 if(saved.schemaVersion!==3)continue; // Earlier traces remain historical, never executable.
 const restored=createSession({...saved.constraints,injectMissing:!!saved.constraints.missing},saved.runtime);
 Object.assign(restored,saved);
 if(restored.runtime==='ollama'&&['WAITING_FOR_AGENT','RUNNING'].includes(restored.state)){restored.state='RUNTIME_ERROR';restored.error='Server restarted during autonomous run; create a new session.';}
 sessions.set(restored.id,restored);
 }catch(e){console.warn('Could not restore saved session:',f);}
}

let writes=new Map();
async function persist(s){
  const payload=JSON.stringify(view(s),null,2);
  const previous=writes.get(s.id)||Promise.resolve();
  const next=previous.catch(()=>{}).then(()=>writeFile(path.join(output,s.id+'.json'),payload));
  writes.set(s.id,next);await next;
}
const mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'application/javascript; charset=utf-8','.mjs':'application/javascript; charset=utf-8','.webp':'image/webp','.png':'image/png'};
const json=(res,status,data)=>{res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(data));};
const body=async(req)=>{let raw='';for await(const data of req){raw+=data;if(raw.length>24000)throw Error('Request too large');}return JSON.parse(raw||'{}');};
const lookup=id=>{const s=sessions.get(id);if(!s)throw Error('Unknown session');return s;};
const server=http.createServer(async(req,res)=>{
 try{
 const u=new URL(req.url,'http://127.0.0.1:'+port);const p=u.pathname;
 if(req.headers.host!=='127.0.0.1:'+port&&req.headers.host!=='localhost:'+port)return json(res,403,{error:'Local host only'});
 if(req.headers.origin&&!['http://127.0.0.1:'+port,'http://localhost:'+port].includes(req.headers.origin))return json(res,403,{error:'Cross-origin request denied'});
 if(p==='/api/config'&&req.method==='GET'){
   let available=false;try{const r=await fetch('http://127.0.0.1:11434/api/tags',{signal:AbortSignal.timeout(1200)});if(r.ok){const j=await r.json();available=j.models.some(x=>x.name===model||x.model===model);}}catch{}
   return json(res,200,{presets,model,available,portfolio:!!root,operatorPrompt,commentaryCatalog,holdCatalog});
 }
 if(p==='/api/objective-preview'&&req.method==='POST'){
   const draft=createSession(await body(req));return json(res,200,draft.contract);
 }
 if(p==='/api/sessions'&&req.method==='POST'){
   const input=await body(req);
   if(!['work','ollama'].includes(input.runtime))throw Error('Select runtime');
   if(sessions.size>=60)throw Error('Restart server before creating more sessions');
   const s=createSession(input,input.runtime);sessions.set(s.id,s);await persist(s);
   return json(res,201,view(s));
 }
 const match=p.match(/^\/api\/sessions\/([a-f0-9-]+)(?:\/(action|review|confirm))?$/);
 if(match){
   const s=lookup(match[1]);
   if(req.method==='GET'&&!match[2])return json(res,200,view(s));
   if(req.method==='POST'&&match[2]==='confirm'){
      confirmObjective(s,await body(req));await persist(s);
      if(s.runtime==='ollama'){
        runAutonomous(s,undefined,model,persist).then(()=>persist(s)).catch(e=>{s.state='RUNTIME_ERROR';s.error=e.message;persist(s).catch(()=>{});});
      }
      return json(res,200,view(s));
   }
   if(req.method==='POST'&&match[2]==='action'){
      if(s.runtime!=='work')throw Error('Only the Work operator can submit actions in Work mode');
      const entry=execute(s,await body(req));await persist(s);return json(res,200,entry);
   }
   if(req.method==='POST'&&match[2]==='review'){
      const input=await body(req);const r=review(s,input.decision,input.comment);await persist(s);return json(res,200,r);
   }
 }
 if(req.method!=='GET')return json(res,405,{error:'Method not allowed'});
 if(p==='/'&&!root){res.writeHead(302,{Location:'/advisor/'});return res.end();}
 if(p==='/advisor'){res.writeHead(302,{Location:'/advisor/'});return res.end();}
 let file;
 if(p.startsWith('/advisor/')){
   const name=p.slice(9)||'index.html';
   if(!['index.html','app.js','style.css','recorded.html','live-evidence.html'].includes(name))return json(res,404,{error:'Not found'});
   file=path.join(here,'public',name);
 }else if(root&&(p==='/'||/^\/(?:src\/[\w.-]+|assets\/[\w.-]+)$/.test(p))){
   file=path.join(root,p==='/'?'index.html':p.slice(1));
 }else return json(res,404,{error:'Not found'});
 const content=await readFile(file);
 res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream','X-Content-Type-Options':'nosniff','Cache-Control':'no-store'});res.end(content);
 }catch(e){json(res,400,{error:String(e.message).slice(0,500)});}
});
server.listen(port,'127.0.0.1',()=>console.log('Advisor: http://127.0.0.1:'+port+'/advisor/ (loopback only)'));
