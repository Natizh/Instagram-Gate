// Executes the actual shipped Scriptable code with mocked iOS APIs and clock.
const assert=require('node:assert/strict'), vm=require('node:vm'), fs=require('node:fs'), path=require('node:path');
const code=fs.readFileSync(path.join(__dirname,'../scriptable/IG Gate Engine.js'),'utf8');
const key='IG_GATE_STATE_V3_2';
const start=new Date(2026,10,27,14,0,0).getTime();
function sim(time=start){
  const db=new Map(); let now=time;
  return {
    get state(){return JSON.parse(db.get(key)||'null')}, seed(s){db.set(key,JSON.stringify(s))},
    advance(ms){now+=ms},
    run(input){let result;class Clock extends Date{constructor(...a){super(...(a.length?a:[now]))}static now(){return now}}
      vm.runInNewContext(code,{Date:Clock,args:{shortcutParameter:input},Keychain:{contains:k=>db.has(k),get:k=>db.get(k),set:(k,v)=>db.set(k,v)},Script:{setShortcutOutput:r=>result=r,complete:()=>{}}});
      assert(result);return JSON.parse(JSON.stringify(result));}
  };
}
let count=0;
function test(name,f){f();count++;console.log('PASS',name)}
const eq=(out,action,restore,previous)=>{assert.equal(out.action,action);if(restore!==undefined)assert.equal(out.restore,restore);if(previous!==undefined)assert.equal(out.previousFocus,previous);};
function launch(s,previous='DayLife',n=2,gateClose=true,opened=true){eq(s.run('OPEN|'+previous),'GATE');if(gateClose)eq(s.run('CLOSE|'+previous),'NOOP');eq(s.run(`GRANT|${n}|${previous}`),'GRANTED');s.advance(2000);eq(s.run('LAUNCH|IG TIMER'),'LAUNCH');if(opened)eq(s.run('OPEN|IG TIMER'),'ALLOW');assert.equal(s.state.usedMinutes,n);}
test('natural expiry + direct restore and CLOSE retry',()=>{let s=sim();launch(s);s.advance(120000);eq(s.run('EXPIRE|'),'FORCE_HOME','YES','DayLife');assert.equal(s.state.session,null);eq(s.run('CLOSE|'),'CLOSED_SESSION','YES','DayLife');eq(s.run('CLOSE|DayLife'),'NOOP');eq(s.run('OPEN|DayLife'),'GATE','NO');assert.equal(s.state.usedMinutes,2)});
test('missing CLOSE after expiry cannot block gate, retries Focus',()=>{let s=sim();launch(s,'Studio');s.advance(120000);eq(s.run('EXPIRE|None'),'FORCE_HOME','YES','Studio');eq(s.run('OPEN|None'),'GATE','YES','Studio');assert.equal(s.state.session,null)});
test('early departure restores immediately without force-home',()=>{let s=sim();launch(s);eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','DayLife');eq(s.run('EXPIRE|DayLife'),'NOOP');eq(s.run('OPEN|DayLife'),'GATE');assert.equal(s.state.usedMinutes,2)});
test('missing initial gate CLOSE never swallows real departure',()=>{let s=sim();launch(s,'DayLife',2,false);eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','DayLife');assert.equal(s.state.session,null)});
test('late initial CLOSE before Launch is harmless',()=>{let s=sim();s.run('OPEN|Studio');s.run('GRANT|3|Studio');eq(s.run('CLOSE|Studio'),'NOOP');eq(s.run('LAUNCH|IG TIMER'),'LAUNCH');eq(s.run('OPEN|IG TIMER'),'ALLOW');eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','Studio')});
test('late initial CLOSE after Launch fails closed, never locks future opens',()=>{let s=sim();launch(s,'DayLife',2,false,false);eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','DayLife');eq(s.run('OPEN|DayLife'),'GATE')});
test('automatic re-open callback missing; real close and expiry still work',()=>{let s=sim();launch(s,'DayLife',2,true,false);eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','DayLife');eq(s.run('OPEN|DayLife'),'GATE')});
test('expiry without automatic re-open callback',()=>{let s=sim();launch(s,'DayLife',2,true,false);s.advance(120000);eq(s.run('EXPIRE|'),'FORCE_HOME','YES','DayLife')});
test('manual re-entry after automatic callback cannot reuse grant',()=>{let s=sim();launch(s);eq(s.run('OPEN|IG TIMER'),'GATE','YES','DayLife');assert.equal(s.state.session,null)});
test('cancellation never charges minutes or starts timer',()=>{let s=sim();eq(s.run('OPEN|DayLife'),'GATE');eq(s.run('CLOSE|DayLife'),'NOOP');eq(s.run('OPEN|DayLife'),'GATE');assert.equal(s.state.usedMinutes,0);eq(s.run('LAUNCH|IG TIMER'),'NOOP')});
test('Sleep and Sonno canonicalize in both early and expiry paths',()=>{for(const n of ['Sleep','Sonno','SLEEP',' sonno ']){let s=sim();launch(s,n);eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','Sonno');let t=sim();launch(t,n);t.advance(120000);eq(t.run('EXPIRE|Nessuna'),'FORCE_HOME','YES','Sonno')}});
test('scheduled external Focus is preserved',()=>{let s=sim();launch(s);eq(s.run('EXPIRE|Sleep'),'FORCE_HOME','NO');eq(s.run('CLOSE|Sonno'),'NOOP');assert.equal(s.state.session,null)});
test('no original Focus: early close turns off IG TIMER, expiry requires no restore',()=>{let s=sim();launch(s,'');eq(s.run('CLOSE|IG TIMER'),'CLOSED_SESSION','YES','');eq(s.run('EXPIRE|'),'NOOP');let t=sim();launch(t,'');t.advance(120000);eq(t.run('EXPIRE|'),'FORCE_HOME','NO')});
test('orphan IG TIMER is turned off before new prompt',()=>{let s=sim();eq(s.run('OPEN|IG TIMER'),'GATE','YES','')});
test('delayed old EXPIRE while newer timer is on does not cancel it',()=>{let s=sim();launch(s);eq(s.run('EXPIRE|IG TIMER'),'NOOP');assert.equal(s.state.session.phase,'running')});
test('late launch cannot open Instagram',()=>{let s=sim();s.run('OPEN|DayLife');s.run('GRANT|2|DayLife');s.advance(31000);eq(s.run('LAUNCH|IG TIMER'),'NOOP','YES','DayLife');assert.equal(s.state.session,null)});
test('duplicate launch cannot open Instagram',()=>{let s=sim();launch(s);eq(s.run('LAUNCH|IG TIMER'),'NOOP')});
test('timer expires before launch: restore only, no Home',()=>{let s=sim();s.run('OPEN|Studio');s.run('GRANT|1|Studio');s.advance(61000);eq(s.run('EXPIRE|'),'RESTORE_ONLY','YES','Studio')});
test('invalid duration never charges, unsupported Focus never changes',()=>{let s=sim();for(let v of ['','0','16','2.5','x','-1'])eq(s.run(`GRANT|${v}|Studio`),'INVALID');eq(s.run('GRANT|3|Work'),'UNSUPPORTED_FOCUS');assert.equal(s.state.usedMinutes,0)});
test('duplicate GRANT does not double-charge',()=>{let s=sim();s.run('OPEN|Studio');eq(s.run('GRANT|3|Studio'),'GRANTED');eq(s.run('GRANT|3|Studio'),'BUSY');assert.equal(s.state.usedMinutes,3)});
test('old version migrates daily total, drops stale expiring state',()=>{let s=sim();s.seed({version:32,day:'2026-11-27',usedMinutes:27,phase:'expiring',grantUntilMs:start-1,previousFocus:'Sleep'});let r=s.run('OPEN|Studio');eq(r,'GATE','NO');assert.equal(r.usedMinutes,27);s.run('GRANT|3|Studio');assert.equal(s.run('STATUS').overThreshold,'YES')});
test('midnight resets committed total but keeps live session until expiry',()=>{let s=sim(new Date(2026,10,27,23,59,30).getTime());launch(s);s.advance(30000);assert.equal(s.run('STATUS').usedMinutes,0);assert.equal(s.state.session.phase,'running');s.advance(120000);eq(s.run('EXPIRE|'),'FORCE_HOME','YES','DayLife')});
test('missed expiry and CLOSE never allow expired authorization',()=>{let s=sim();launch(s,'Studio',1,true,false);s.advance(61000);eq(s.run('OPEN|'),'GATE','YES','Studio');assert.equal(s.state.session,null)});
test('recovery record expires without locking the gate',()=>{let s=sim();launch(s);s.advance(120000);s.run('EXPIRE|');s.advance(121000);eq(s.run('OPEN|'),'GATE','NO');assert.equal(s.state.session,null)});
test('missing and unrecognized input do not start session',()=>{let s=sim();eq(s.run(undefined),'STATUS');eq(s.run('nonsense'),'INVALID_COMMAND');assert.equal(s.state.session,null)});
test('array-wrapped single text input works',()=>{let s=sim();eq(s.run(['OPEN|Sleep']),'GATE');eq(s.run(['GRANT|1|Sleep']),'GRANTED');assert.equal(s.state.session.previous,'Sonno')});
console.log(`${count} engine scenarios passed.`);
