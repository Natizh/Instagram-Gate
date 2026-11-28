// Instagram Gate 3.4.0 — committed minutes; bounded authorization, independent cleanup.
// Uses the 3.2 state key to preserve today's count. Old sessions are discarded on upgrade.
const KEY = 'IG_GATE_STATE_V3_2';
const VERSION = 34;
const now = Date.now();
const day = (d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`)(new Date(now));
const RESTORE_WINDOW = 120000;
const LAUNCH_WINDOW = 30000;
function focus(raw) {
  const text = String(raw ?? '').trim();
  switch (text.toLowerCase().replace(/\s+/g,' ')) {
    case '': case 'none': case 'no focus': case 'no current focus': case 'nessuna':
    case 'nessuno': case 'nessuna full immersion': case 'nessun focus': case 'null':
    case '(null)': case 'undefined': return '';
    case 'sleep': case 'sonno': return 'Sonno';
    case 'daylife': return 'DayLife';
    case 'studio': return 'Studio';
    case 'ig timer': return 'IG TIMER';
    default: return text;
  }
}
const supported = f => ['', 'DayLife', 'Studio', 'Sonno'].includes(f);
function fresh() { return {version:VERSION, day, usedMinutes:0, session:null, recovery:null}; }
function load() {
  let s = fresh(), old;
  try { if (Keychain.contains(KEY)) old=JSON.parse(Keychain.get(KEY)); } catch (_) {}
  if (!old || typeof old !== 'object') return s;
  if (old.day===day && Number.isFinite(old.usedMinutes) && old.usedMinutes>=0) s.usedMinutes=Math.floor(old.usedMinutes);
  if (old.version===VERSION) {
    const a=old.session;
    if(a && ['pending','running'].includes(a.phase) && Number.isFinite(a.until) && Number.isFinite(a.created) && supported(focus(a.previous)))
      s.session={phase:a.phase,until:a.until,created:a.created,previous:focus(a.previous),allowOpen:!!a.allowOpen};
    const r=old.recovery;
    if(r && Number.isFinite(r.until) && r.until>now && supported(focus(r.previous)))
      s.recovery={previous:focus(r.previous),until:r.until};
  }
  return s;
}
const s=load();
function response(action, extra={}) {
  return {ok:'YES',version:VERSION,day:s.day,usedMinutes:s.usedMinutes,
    overThreshold:s.usedMinutes>=30?'YES':'NO',phase:s.session?.phase??'idle',
    grantUntilMs:s.session?.until??0,previousFocus:'',restore:'NO',action,...extra};
}
function endSession() {
  if(s.session) s.recovery={previous:s.session.previous,until:now+RESTORE_WINDOW};
  s.session=null; // authorization is revoked BEFORE any iOS action
}
function restore(current) {
  const r=s.recovery;
  if(!r) return {};
  // A real Focus already active takes precedence (including scheduled Sleep).
  if(current && current!=='IG TIMER') {s.recovery=null;return {};}
  if(!r.previous && !current) {s.recovery=null;return {};}
  // Do not consume recovery merely because a command was issued. A later event
  // can retry restoration if iOS interrupted the shortcut before Set Focus.
  return {restore:'YES',previousFocus:r.previous};
}
let raw=args.shortcutParameter;
if(Array.isArray(raw)&&raw.length===1) raw=raw[0];
const parts=typeof raw==='string'?raw.split('|'):[];
const command=(parts[0]||'STATUS').trim().toUpperCase();
const current=focus(parts.slice(1).join('|'));
let out;
switch(command) {
  case 'OPEN': {
    if(s.session?.phase==='running' && s.session.until>now && current==='IG TIMER' && s.session.allowOpen) {
      s.session.allowOpen=false;
      out=response('ALLOW');break;
    }
    // No REENTRY state: an expired/stale or already-consumed grant always
    // becomes a new gate. A missing CLOSE cannot lock future openings.
    endSession();
    // A stray timer without a grant must not prevent the next gate.
    if(current==='IG TIMER' && !s.recovery) s.recovery={previous:'',until:now+RESTORE_WINDOW};
    const repair=restore(current);
    out=response('GATE',repair);break;
  }
  case 'GRANT': {
    const n=Number(parts[1]);
    const previous=focus(parts.slice(2).join('|'));
    if(!parts[1]?.trim() || !Number.isInteger(n) || n<1 || n>15) {out=response('INVALID');break;}
    if(!supported(previous)) {out=response('UNSUPPORTED_FOCUS');break;}
    if(s.session) {out=response('BUSY');break;}
    s.usedMinutes+=n;
    s.recovery=null;
    s.session={phase:'pending',created:now,until:now+n*60000,previous,allowOpen:false};
    out=response('GRANTED',{grantedMinutes:n});break;
  }
  case 'LAUNCH': {
    const a=s.session;
    if(a?.phase==='pending' && a.until>now && now-a.created<=LAUNCH_WINDOW && current==='IG TIMER') {
      a.phase='running'; a.allowOpen=true;
      out=response('LAUNCH');break;
    }
    // An unsolicited or duplicate Focus-on event never opens Instagram.
    // Recover a pending grant if its launch was late or its timer is gone.
    if(a?.phase==='pending') endSession();
    out=response('NOOP',a?.phase==='pending'?restore(current):{});break;
  }
  case 'CLOSE': {
    // The deliberate Home before the prompt can produce no event, one event,
    // or a delayed event. Never reserve a future CLOSE to be ignored blindly.
    // Before actual launch, CLOSE cannot terminate a newly granted session.
    if(s.session?.phase==='pending' && s.session.until>now && now-s.session.created<=LAUNCH_WINDOW) {out=response('NOOP');break;}
    endSession();
    const repair=restore(current);
    out=response(repair.restore==='YES'?'CLOSED_SESSION':'NOOP',repair);break;
  }
  case 'EXPIRE': {
    const a=s.session;
    // Ignore a delayed Focus-off callback if a newer timer is visibly on.
    if(a && current==='IG TIMER' && a.until>now) {out=response('NOOP');break;}
    const wasRunning=a?.phase==='running';
    endSession();
    const repair=restore(current);
    out=response(wasRunning?'FORCE_HOME':repair.restore==='YES'?'RESTORE_ONLY':'NOOP',repair);break;
  }
  case 'RESET': Object.assign(s,fresh());out=response('RESET');break;
  case 'STATUS': out=response('STATUS');break;
  default: out=response('INVALID_COMMAND');break;
}
Keychain.set(KEY,JSON.stringify(s));
Script.setShortcutOutput(out);
Script.complete();
