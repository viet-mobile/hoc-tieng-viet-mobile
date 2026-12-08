const {spawn}=require('node:child_process'),path=require('node:path'),assert=require('node:assert/strict');
const PLATFORM=require('./helpers/platform'),{CDPClient}=require('./test_browser_runtime');
const GUIDE=JSON.parse(require('fs').readFileSync(path.resolve(__dirname,'..','regional_admin','teaching_guide.json'),'utf8')).jeonju;const ROOT=path.resolve(__dirname,'..'),PORT=8996,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const fixtureArg=process.argv.find(a=>a.startsWith('--live-fixture='));
const fixture=fixtureArg?JSON.parse(require('fs').readFileSync(fixtureArg.slice('--live-fixture='.length),'utf8')):null;
(async()=>{
 const server=spawn(PLATFORM.PYTHON,['-m','http.server',String(PORT),'--directory',path.join(ROOT,'dist')],{stdio:'ignore'});
 const chrome=spawn(PLATFORM.CHROME,['--headless=new','--remote-debugging-port='+(PORT+1000),'--no-first-run','--host-resolver-rules=MAP course-timetable.test 127.0.0.1','--no-proxy-server','--user-data-dir='+path.join(PLATFORM.TMP,'timetable-'+process.pid)],{stdio:'ignore'});
 let cdp;
 try{
  let tabs;for(let i=0;i<80&&!tabs;i++){try{tabs=await(await fetch(`http://127.0.0.1:${PORT+1000}/json/list`)).json();}catch{await sleep(250);}}
  cdp=new CDPClient(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await cdp.connect();await cdp.send('Runtime.enable');await cdp.send('Page.enable');
  const errors=[];cdp.on('Runtime.exceptionThrown',e=>errors.push(e.exceptionDetails.exception?.description||e.exceptionDetails.text));
  await cdp.send('Page.addScriptToEvaluateOnNewDocument',{source:`const timetableFixture=${JSON.stringify(fixture)};const timetableFetch=window.fetch.bind(window);window.fetch=(u,o)=>String(u).includes('/api/regional/curriculum')&&timetableFixture?Promise.resolve({ok:true,status:200,json:async()=>timetableFixture}):String(u).includes('/api/regional/')?Promise.resolve({ok:false,status:404,json:async()=>({})}):timetableFetch(u,o);`});
  await cdp.send('Page.navigate',{url:`http://${fixture?'course-timetable.test':'127.0.0.1'}:${PORT}/jeonju/index.html`});
  const E=async expression=>{const r=await cdp.send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  for(let i=0;i<240;i++){if(await E("document.readyState==='complete'&&typeof window.setLang==='function'"))break;await sleep(250);}
  let checked=0;
  for(const lang of ['ko','vi']){
   await E(`window.setLang('${lang}');document.querySelector('[data-tab="curriculum"]').click()`);await sleep(500);
   const result=await E(`(()=>{const out=[];for(const card of document.querySelectorAll('[data-syl]')){const plan=card.querySelector('.curr-plan');if(!plan)continue;const wk=Number(card.dataset.syl.replace(/^(wk|s)/,''));if(!wk)continue;out.push({week:wk,summary:plan.querySelector('summary').textContent,rows:[...plan.querySelectorAll('[data-plan-kind]')].map(row=>({kind:row.dataset.planKind,part:Number(row.dataset.planPart),time:row.querySelector('.curr-plan-t').textContent,text:row.querySelector('.curr-plan-n').textContent})),planRows:[...plan.querySelectorAll('.curr-plan-row')].map(row=>({text:row.querySelector('.curr-plan-n').textContent,sit:row.classList.contains('curr-plan-sit'),isBreak:row.classList.contains('curr-plan-break')})),text:plan.textContent});}return out;})()`);
   if(result.length!==16)console.log(await E("({errors:"+JSON.stringify(errors)+",plans:document.querySelectorAll('.curr-plan').length,cards:document.querySelectorAll('[data-syl]').length,guide:typeof JEONJU_TEACHING_GUIDE})"));
   assert.equal(result.length,16,`${lang}: 16 timetable classes`);
   for(const card of result){
    const general=card.rows.filter(r=>r.kind==='course-vocab'),wt=card.rows.filter(r=>r.kind==='watchtower-vocab');
    const plan=GUIDE.units.find(u=>u.unit===card.week).timePlan;let at=0;const exp={'course-vocab':[],'watchtower-vocab':[]};
    for(const p of plan){const f=n=>Number.isInteger(n)?String(n):String(n);if(p[5]&&p[5].kind)exp[p[5].kind].push(f(at)+'–'+f(at+p[1]));at+=p[1];}
    assert.deepEqual(general.map(r=>r.time),exp['course-vocab']);
    assert.deepEqual(wt.map(r=>r.time),exp['watchtower-vocab']);
    if(card.week<=6){
     assert.deepEqual(general.map(r=>r.part),[0,1,2,3,4]);
    }else if(card.week<=15){
     assert.equal(general.length,0,`${lang}: week ${card.week} has no course-vocab blocks`);
     assert.equal(wt.length,0,`${lang}: week ${card.week} has no watchtower-vocab blocks`);
     const saRows=card.planRows.filter(r=>/학생 과제 준비 및 연습|Chuẩn bị và tập luyện bài tập học viên/.test(r.text));
     assert.equal(saRows.length,2,`${lang}: week ${card.week} has two student assignment blocks`);
     for(const row of saRows)assert(row.sit,`${lang}: seated student assignment: ${row.text}`);
    }
    if(card.week===16){
     const labels=card.planRows.map(r=>r.text);
     const circuit=labels.findIndex(t=>lang==='ko'?t.includes('순회감독자 격려사'):t.includes('giám thị vòng quanh'));
     const instructorA=labels.findIndex(t=>t.includes(lang==='ko'?'A 강사 격려사':'giảng viên A'));
     assert(circuit>=0&&instructorA>circuit,`${lang}: circuit overseer talk precedes instructor A`);
     assert.equal(card.planRows.filter(r=>r.isBreak).length,0,`${lang}: final class has no break`);
     const seatedRows=card.planRows.filter(r=>/파수대 집회 실연|학생들 경험담 발표|격려사|Trình diễn buổi học Tháp Canh|Học viên trình bày kinh nghiệm|Lời khích lệ/.test(r.text));
     assert.equal(seatedRows.length,5,`${lang}: rehearsal, experience sharing, and three encouragement talks`);
     for(const row of seatedRows){
      assert(row.sit,`${lang}: seated final-class item: ${row.text}`);
     }
     assert(card.summary.includes(lang==='ko'?'순회감독자 10분':'Giám thị vòng quanh 10 phút'),`${lang}: circuit overseer owner total`);
    }
    if(card.week<=4){
     const has34=general.every(r=>lang==='ko'?/\(34개\)/.test(r.text):/\(34 từ\)/.test(r.text));
     if(!has34)console.log({lang,week:card.week,general:general.map(r=>r.text)});
     assert(has34);
    }
    if(lang==='vi')assert(!/[가-힣]/.test(card.text),`Vietnamese timetable week ${card.week}`);
    assert(/(A 강사|GV A)/.test(card.summary)&&(card.week<=6?/(보조자|Trợ giảng)/.test(card.summary):/(조별 활동|Hoạt động nhóm|순회감독자|Giám thị vòng quanh)/.test(card.summary)),'owner totals');checked++;
   }
   if(lang==='vi'){
    const blanks=await E("[...document.querySelectorAll('.curr-assign-text')].filter(e=>!e.textContent.trim()).length");
    assert.equal(blanks,0,'Vietnamese weekly assignments have no blank labels');
   }
  }
  // Long Vietnamese category/range labels must still fit a phone screen.
  await cdp.send('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:true});
  await E("(()=>{const plan=document.querySelector('.curr-plan');const card=plan.closest('.group-card');if(card?.dataset.open==='false')card.querySelector('.group-head').click();plan.open=true;})()");await sleep(200);
  assert(await E('document.documentElement.scrollWidth<=window.innerWidth+1'));
  assert.deepEqual(errors,[]);console.log(`${checked} rendered timetable checks passed: all five ranges, durations, owner totals, Vietnamese, phone layout; runtime exceptions 0.`);
 }finally{cdp?.close();chrome.kill();server.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
