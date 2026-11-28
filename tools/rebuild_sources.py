#!/usr/bin/env python3
"""Construct 3.4 workflows using the previously working 3.2/3.3 action encodings.
Usage: python3 rebuild_sources.py /path/to/3.3/sources (development only).
The shipped sources are already generated; installation needs no previous package.
"""
import copy, pathlib, plistlib, sys, uuid
ROOT=pathlib.Path(__file__).resolve().parent.parent
SOURCE=pathlib.Path(sys.argv[1])
ID='WFWorkflowActionIdentifier'; P='WFWorkflowActionParameters'
def uid(): return str(uuid.uuid4()).upper()
def act(name, **params): return {ID:'is.workflow.actions.'+name,P:params}
def att(value): return {'Value':value,'WFSerializationType':'WFTextTokenAttachment'}
def ref(a,name='Text',**extras): return {'OutputUUID':a[P]['UUID'],'Type':'ActionOutput','OutputName':name,**extras}
def var(name): return {'Type':'Variable','VariableName':name}
def token(text, refs): return {'Value':{'string':text,'attachmentsByRange':{f'{{{i}, 1}}':v for i,v in refs.items()}},'WFSerializationType':'WFTextTokenString'}
def txt(text,refs=None): return act('gettext',UUID=uid(),WFTextActionText=token(text,refs) if refs is not None else text)
def setvar(name,value): return act('setvariable',UUID=uid(),WFInput=att(value),WFVariableName=name)
def getkey(name,key): return act('getvalueforkey',UUID=uid(),WFDictionaryKey=key,WFInput=att(var(name)))
def get_text_key(name,key):
    a=getkey(name,key); b=txt('\ufffc',{0:ref(a,'Dictionary Value')}); return [a,b],ref(b)
def branch(value,equals,yes,no=None):
    g=uid(); out=[act('conditional',GroupingIdentifier=g,WFControlFlowMode=0,WFCondition=4,WFConditionalActionString=equals,WFInput={'Type':'Variable','Variable':att(value)})]+yes
    if no is not None: out += [act('conditional',GroupingIdentifier=g,WFControlFlowMode=1)]+no
    return out+[act('conditional',GroupingIdentifier=g,WFControlFlowMode=2,UUID=uid())]
def focus_set(name,on=True):
    # A placeholder is substituted by prepare.py using the installed binding, or by an import question.
    a=act('dnd.set',Operation='Turn',Enabled=int(on),FocusModes={'Identifier':'com.apple.donotdisturb.mode.default','DisplayString':'Do Not Disturb'},UUID=uid())
    a['_IGFocusBinding']=name
    return a
def restore(response):
    a,rv=get_text_key(response,'restore'); b,fv=get_text_key(response,'previousFocus')
    mapping=branch(fv,'DayLife',[focus_set('DayLife')],branch(fv,'Studio',[focus_set('Studio')],branch(fv,'Sonno',[focus_set('Sonno')],[focus_set('IG TIMER',False)])))
    return a+branch(rv,'YES',b+mapping)
def engine(command, response):
    a={ID:'dk.simonbs.Scriptable.ParameterizedRunScriptIntent',P:{'UUID':uid(),'fileName':'IG Gate Engine','ShowWhenRun':False,'parameter':att(ref(command))}}
    b=setvar(response,ref(a,'Output')); c,v=get_text_key(response,'action')
    return [a,b]+c,v

def event_prefix(name, response):
    f=act('dnd.getfocus',UUID=uid()); t=txt('\ufffc',{0:ref(f,'Current Focus',Aggrandizements=[{'Type':'WFPropertyVariableAggrandizement','PropertyName':'Name'}])}); c=txt(name+'|\ufffc',{len(name)+1:ref(t)})
    s,v=engine(c,response); return [f,t,c]+s,v

def alert(title,message):return act('alert',WFAlertActionTitle=title,WFAlertActionMessage=message,WFAlertActionCancelButtonShown=False)
def home(): return act('returntohomescreen')
def exit_(): return act('exit')

def base(name): return plistlib.loads((SOURCE/(name+'.plist')).read_bytes())
def write(name, steps):
    w=base(name); questions=[]
    for i,a in enumerate(steps):
        target=a.pop('_IGFocusBinding',None)
        if target:
            label='Sonno / Sleep (the system Sleep Focus)' if target=='Sonno' else target
            questions.append({'ActionIndex':i,'Category':'Parameter','ParameterKey':'FocusModes','Text':f'Select the Focus mode: {label}.'})
    w['WFWorkflowActions']=steps; w['WFWorkflowImportQuestions']=questions
    (ROOT/'sources'/(name+'.plist')).write_bytes(plistlib.dumps(w,sort_keys=False))

# Open: existing menu, prompt and GRANT parameter wiring are preserved exactly.
name='IG · Open'; old=base(name)['WFWorkflowActions']; prefix,v=event_prefix('OPEN','GateResponse')
assert old[13][P]['WFDictionaryKey']=='usedMinutes' and old[38][ID].endswith('gettext')
# Original prompt through grant action output; reuse existing UUIDs and names.
prompt=copy.deepcopy(old[13:39]); grant_ref=ref(prompt[-1]); timer=copy.deepcopy(old[43:47]); timer[-1]['_IGFocusBinding']='IG TIMER'
invalid=branch(grant_ref,'INVALID',[alert('Invalid duration','Enter a whole number from 1 to 15.')],branch(grant_ref,'UNSUPPORTED_FOCUS',[alert('Unsupported Focus','Use DayLife, Studio, Sonno / Sleep, or no Focus. Your current Focus has not been changed.')],[alert('Instagram Gate','No new session was started. Reopen Instagram to try again.')]))
steps=prefix+branch(v,'ALLOW',[exit_()])+branch(v,'GATE',restore('GateResponse')+[home()]+prompt+branch(grant_ref,'GRANTED',timer,invalid),[home(),alert('Instagram Gate','The session could not be read. Reopen Instagram to try again.')])
write(name,steps)
# Launch: only a fresh pending grant can open Instagram. No extra automation.
name='IG · Launch'; prefix,v=event_prefix('LAUNCH','LaunchResponse'); old=base(name)['WFWorkflowActions']
assert old[0][ID].endswith('delay') and old[1][ID].endswith('openapp')
# Wait before marking the grant as running, leaving time for the gate CLOSE.
steps=[copy.deepcopy(old[0])]+prefix+branch(v,'LAUNCH',[copy.deepcopy(old[1])],restore('LaunchResponse'))
write(name,steps)
# Close: invalidate state and restore if needed, without touching the other app.
name='IG · Close'; prefix,v=event_prefix('CLOSE','CloseResponse'); write(name,prefix+restore('CloseResponse'))
# Expire: invalidate state first; Home before restore (CLOSE may independently retry).
name='IG · Expire'; prefix,v=event_prefix('EXPIRE','ExpireResponse'); write(name,prefix+branch(v,'FORCE_HOME',[home()])+restore('ExpireResponse'))
