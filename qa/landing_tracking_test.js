// Fills the landing page form as if on the live address, with the backend, Google and Meta all faked: nothing real is sent.
// Run: NODE_PATH=$(npm root -g) node qa/landing_tracking_test.js
// Checks who gets counted where: Google and Meta each count a lead once, Meta never gets a Google click, junk counts nowhere.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),HOST='https://lp.themedicogroup.com';
const T={html:'text/html',js:'text/javascript',webp:'image/webp',png:'image/png',svg:'image/svg+xml',mp4:'video/mp4'};
const LEAD='AW-716871487/0XCcCLGxyIsdEL-u6tUC',sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const GT="{const h=a=>{a=[...a];_seen(['g',...a.slice(0,3).map(x=>x instanceof Date?0:typeof x=='object'?{...x,event_callback:undefined}:x)]);a[0]=='event'&&a[2]&&a[2].event_callback&&a[2].event_callback()};dataLayer.filter(x=>x.length).forEach(h);const p=dataLayer.push;dataLayer.push=x=>{p.call(dataLayer,x);x.length&&h(x)}}";
const FB="{const h=a=>_seen(['m',...a]);const q=fbq.queue.slice();fbq.callMethod=(...a)=>h(a);q.forEach(a=>h([...a]))}";
let bad=0;const fail=m=>{bad++;console.log('FAIL',m)};
// name, link, email, backend answer, Google leads wanted, Meta leads wanted
const C=[['Google click','?gclid=G1&utm_source=google','a.b@clinic.ca',{success:true},1,0],['Meta click','?fbclid=F1&utm_source=facebook','a.b@clinic.ca',{success:true},1,1],
 ['no ad','','a.b@clinic.ca',{success:true},1,1],['our own test address','?fbclid=F1','qa@example.com',{success:true},1,0],
 ['junk','?fbclid=F1','a.b@clinic.ca',{success:true,junk:true},0,0],['refused','','a.b@clinic.ca',{success:false},0,0],
 ['came back later without the ad link','','a.b@clinic.ca',{success:true},1,0,'?gclid=G1&utm_source=google&utm_term=dental+construction',89,'G1'],
 ['came back after 91 days','','a.b@clinic.ca',{success:true},1,1,'?gclid=G1&utm_source=google',91,''],
 ['Google first, Meta click later','?fbclid=F2&utm_source=facebook','a.b@clinic.ca',{success:true},1,1,'?gclid=G1&utm_source=google',1,'F2']];
(async()=>{const b=await chromium.launch();
const run=async(host,[name,qs,email,reply,wantG,wantM,first,age,wantId])=>{const c=await b.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'}),seen=[],posts=[];
 await c.exposeFunction('_seen',a=>seen.push(a));
 await c.route('**/*',r=>{const u=new URL(r.request().url());
  if(u.origin==host){let f=ROOT+decodeURIComponent(u.pathname);if(f.endsWith('/'))f+='index.html';return fs.existsSync(f)?r.fulfill({path:f,contentType:T[f.split('.').pop()]||'text/plain'}):(fail('missing file '+u.pathname),r.fulfill({status:404}))}
  if(u.hostname=='script.google.com'){posts.push(JSON.parse(r.request().postData()));return r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'application/json',body:JSON.stringify(reply)})}
  if(u.hostname=='www.googletagmanager.com')return r.fulfill({contentType:T.js,body:GT});
  if(u.hostname=='connect.facebook.net')return r.fulfill({contentType:T.js,body:FB});
  return r.abort()});
 const p=await c.newPage();p.on('pageerror',e=>fail(name+' script error '+e.message));
 if(first){await p.goto(host+'/landing/'+first);if(age)await p.evaluate(a=>{const o=JSON.parse(localStorage.medico_ad);o.t-=a*864e5;localStorage.medico_ad=JSON.stringify(o)},age)}
 await p.goto(host+'/landing/'+qs);const f=p.locator('[data-form]').first();
 await f.locator('.opt').first().click();await f.locator('.opt').nth(1).click();
 await f.locator('[name=full_name]').fill('Ann Bee');await f.locator('[name=phone]').fill('604 555 0100');await f.locator('[name=email]').fill(email);await f.locator('.go').click();
 if(reply.success){await p.waitForURL('**/thank-you.html',{timeout:6000}).catch(()=>fail(name+': no thank-you page'));await p.waitForTimeout(300);await p.reload();await p.waitForTimeout(300)}else await p.waitForTimeout(500);
 const live=host==HOST,g=seen.filter(x=>x[0]=='g'&&x[2]=='conversion'&&x[3].send_to==LEAD),m=seen.filter(x=>x[0]=='m'&&x[1]=='track'&&x[2]=='Lead'),d=posts[0]||{};
 const G=new Set(g.map(x=>x[3].transaction_id)).size;
 if(wantId!==undefined&&(d.gclid||d.fbclid||'')!==wantId)fail(`${name}: saved ad click '${d.gclid||d.fbclid||''}', wanted '${wantId}'`);
 if(wantId==='F2'&&d.gclid)fail(name+': two ad clicks mixed');
 if(G!=(live?wantG:0))fail(`${name}: ${G} Google leads`);
 if(g.some(x=>x[3].transaction_id!==d.submitted_at))fail(name+': Google id does not match the lead');
 if(m.length!=(live?wantM:0))fail(`${name}: ${m.length} Meta leads`);
 if(m.some(x=>x[4].eventID!==d.event_id))fail(name+': Meta id does not match the backend, it would count twice');
 const st=seen.filter(x=>x[0]=='m'&&x[2]=='FormStart');
 if(st.length!=(live&&name!='Google click'?1:0))fail(`${name}: ${st.length} form starts`);
 if(st.some(x=>x.length>3))fail(name+': form start carried an answer');
 if(live){const am=seen.filter(x=>x[0]=='m'&&x[1]=='init').pop()[3]||{};
  if(wantM&&(am.em!=sha(email)||am.ph!=sha('16045550100')||am.fn!=sha('ann')||am.ln!=sha('bee')))fail(name+': Meta match details wrong');
  if(!wantM&&Object.keys(am).length)fail(name+': sent match details to Meta');
  if(seen.some(x=>x[0]=='m'&&/clinic\.ca|Ann|604|Dental|Medical/.test(JSON.stringify(x))))fail(name+': an answer or contact detail went to Meta in plain text');
  if(!seen.some(x=>x[0]=='m'&&x[2]=='PageView'))fail(name+': no Meta page view')}else if(seen.length)fail('tags ran off the live address');
 await c.close()};
await Promise.all([...C.map(x=>run(HOST,x)),run('https://preview.test',C[1])]);
console.log(`${C.length+1} cases, ${bad} problems`);await b.close();process.exit(bad?1:0)})();
