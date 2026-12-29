// Opens the main page and every Google keyword version as if on the live address, with the backend and all tags
// faked, so nothing real is sent. Run: NODE_PATH=$(npm root -g) node qa/google_pages_test.js [screenshot folder]
// Checks: every file loads, hero fits the first screen at 5 sizes, one Google lead per accepted form, none for junk or errors.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..'),HOST='https://lp.themedicogroup.com',shots=process.argv[2];
const slugs=fs.readdirSync(ROOT+'/landing/g').sort(),pages=['landing/',...slugs.map(s=>`landing/g/${s}/`)];
const T={html:'text/html',js:'text/javascript',webp:'image/webp',png:'image/png',svg:'image/svg+xml',mp4:'video/mp4'};
const LEAD='AW-716871487/0XCcCLGxyIsdEL-u6tUC';let bad=0;const fail=m=>{bad++;console.log('FAIL',m)};
(async()=>{const b=await chromium.launch();
const open=async(url,size,reply,conv,posts)=>{const c=await b.newContext({viewport:{width:size[0],height:size[1]},reducedMotion:'reduce'});
 await c.exposeFunction('_seen',a=>conv.push(a));
 await c.route('**/*',r=>{const u=new URL(r.request().url());
  if(u.href.startsWith(HOST)){let f=ROOT+decodeURIComponent(u.pathname);if(f.endsWith('/'))f+='index.html';if(!fs.existsSync(f)){fail(`${url} asks for a missing file ${u.pathname}`);return r.fulfill({status:404})}return r.fulfill({path:f,contentType:T[f.split('.').pop()]||'text/plain'})}
  if(u.hostname=='script.google.com'){posts.push(JSON.parse(r.request().postData()));return r.fulfill({status:reply==='500'?500:200,headers:{'access-control-allow-origin':'*'},contentType:'application/json',body:reply==='500'?'{}':JSON.stringify(reply)})}
  if(u.hostname=='www.googletagmanager.com')return r.fulfill({contentType:'text/javascript',body:"{const h=a=>{a=[...a];if(a[0]=='event'){_seen([a[1],a[2].send_to,a[2].transaction_id]);a[2].event_callback&&a[2].event_callback()}};dataLayer.filter(x=>x.length).forEach(h);const p=dataLayer.push;dataLayer.push=x=>{p.call(dataLayer,x);x.length&&h(x)}}"});
  return r.abort()});
 const p=await c.newPage();p.on('pageerror',e=>fail(url+' script error '+e.message));await p.goto(HOST+'/'+url+'?gclid=TEST&utm_campaign=test&utm_term=test');return[c,p]};
const fill=async p=>{const f=p.locator('[data-form]').first();await f.locator('.opt').first().click();await f.locator('.opt').nth(1).click();await f.locator('[name=full_name]').fill('Test Person');await f.locator('[name=phone]').fill('6045550100');await f.locator('[name=email]').fill('test@example.com');await f.locator('.go').click()};
const one=async u=>{
 for(const z of [[360,740],[390,844],[820,1180],[1024,768],[1440,900]]){const[c,p]=await open(u,z,{},[],[]);await p.waitForTimeout(250);
  const m=await p.evaluate(()=>{const r=s=>document.querySelector(s).getBoundingClientRect();return{h:r('#x1-h').bottom,s:r('#x1-h+p').bottom,c:r('.x1-card .btn').bottom,w:document.documentElement.scrollWidth}});
  if(m.c>z[1])fail(`${u} at ${z}: button ends at ${Math.round(m.c)}`);if(m.w>z[0])fail(`${u} at ${z}: page is ${m.w} wide`);
  if(shots)await p.screenshot({path:`${shots}/${u.replace(/\W+/g,'_')}${z[0]}.png`});await c.close()}
 for(const[name,reply,want]of[['accepted',{success:true},1],['junk',{success:true,junk:true},0],['refused',{success:false},0],['server error','500',0]]){
  if(u!='landing/'&&u!=pages[1]&&name!='accepted')continue;const conv=[],posts=[],[c,p]=await open(u,[390,844],reply,conv,posts);await fill(p);
  if(name=='accepted'||name=='junk')await p.waitForURL('**/thank-you.html',{timeout:5000}).catch(()=>fail(`${u} ${name}: no thank-you page`));else{await p.waitForTimeout(500);if(p.url().includes('thank'))fail(`${u} ${name}: thanked a lead that was not saved`)}
  const n=new Set(conv.filter(x=>x[0]=='conversion'&&x[1]==LEAD).map(x=>x[2])).size;if(n!=want)fail(`${u} ${name}: ${n} Google leads, expected ${want}`);
  const d=posts[0]||{},pg=u=='landing/'?'one-page':u.slice(8,-1);if(posts.length!=1||d.gclid!='TEST'||d.utm_term!='test'||d.page!=pg)fail(`${u} ${name}: lead sent without its click details or page (${d.page})`);await c.close()}};
const todo=[...pages];await Promise.all([1,2,3,4,5,6].map(async()=>{while(todo.length)await one(todo.shift())}));
console.log(`${pages.length} pages checked, ${bad} problems`);await b.close();process.exit(bad?1:0)})();
