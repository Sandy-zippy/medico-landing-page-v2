// Google, Meta and Clarity for every page under /landing/. Loads only on the live address, so previews and tests never
// count. Meta's pixel is the account's existing one (1088731400165523); Google's lead action is "Medico LP - Lead (form sent)".
if(location.hostname==='lp.themedicogroup.com'){
window.medicoLead=(()=>{try{return JSON.parse(sessionStorage.getItem('medico_thanks')||'{}')}catch(e){return{}}})();
window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());
gtag('config','GT-NCTZ3T2L',{allow_enhanced_conversions:true});gtag('config','G-HSJ06CG134');
{const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=GT-NCTZ3T2L';document.head.append(s)}
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init','1088731400165523',medicoLead.am||{});fbq('track','PageView');
(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src='https://www.clarity.ms/tag/'+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,'clarity','script','yqdd3hg3fm');
 // First answer tapped on the form. Meta learns from it because sent forms are too few. Once per visit, no answers attached, never for Google clicks.
 {const q=new URLSearchParams(location.search);if(!['gclid','wbraid','gbraid'].some(k=>q.get(k))&&(q.get('utm_source')||'').toLowerCase()!='google')
  document.addEventListener('click',e=>{if(!e.target.closest('[data-form] .opt'))return;try{if(sessionStorage.getItem('medico_start_fired'))return;sessionStorage.setItem('medico_start_fired','1')}catch(x){}fbq('trackCustom','FormStart')},true)}
// Thank-you page only. The ids are there only when the backend accepted the lead (never junk), and each fires once per tab.
if(/thank-you/.test(location.pathname)){const once=(k,id,f)=>{try{if(id&&sessionStorage.getItem(k)!==id){sessionStorage.setItem(k,id);f()}}catch(e){}};
 // Meta's one browser Lead. Same event_id as the backend's Lead, so Meta counts one. Never set for Google clicks.
 once('medico_lead_fired',medicoLead.meta_eid,()=>fbq('track','Lead',{},{eventID:medicoLead.meta_eid}));
 // Backstop for the Google lead sent before the redirect. Same transaction_id, so Google counts one.
 once('medico_gads_fired',medicoLead.gads_tid,()=>gtag('event','conversion',{send_to:'AW-716871487/0XCcCLGxyIsdEL-u6tUC',transaction_id:medicoLead.gads_tid}))}
}
