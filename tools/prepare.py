#!/usr/bin/env python3
"""Build the 3.4.0 workflows using an actual locally installed Scriptable action.
Read only the named Instagram Gate shortcuts; never modify the Shortcuts database.
No network, no dependencies other than Python's standard library.
"""
import argparse
import copy
from contextlib import closing
import pathlib
import plistlib
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = ('IG · Open', 'IG · Close', 'IG · Expire', 'IG · Launch')
SAMPLE = 'IG · Scriptable Sample'
MARKER = 'IG_GATE_SAMPLE_INPUT'
LEGACY = 'dk.simonbs.Scriptable.ParameterizedRunScriptIntent'
ID = 'WFWorkflowActionIdentifier'
PARAMS = 'WFWorkflowActionParameters'


def walk(value, path=()):
    yield path, value
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, path + (k,))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk(v, path + (i,))


def replace_path(value, path, replacement):
    assert path
    for part in path[:-1]:
        value = value[part]
    value[path[-1]] = copy.deepcopy(replacement)


def actions_from(blob):
    p = plistlib.loads(blob)
    if isinstance(p, dict):
        p = p.get('WFWorkflowActions')
    if not isinstance(p, list) or not all(isinstance(a, dict) for a in p):
        raise ValueError('Unrecognized workflow action list')
    return p


def db_workflows(path):
    # URI mode=ro is enforced by SQLite. Never copy, write or inspect other shortcuts.
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True, timeout=5)) as db:
        db.execute('PRAGMA query_only=ON')
        names = (SAMPLE,) + NAMES
        rows = db.execute('SELECT s.ZNAME, a.ZDATA FROM ZSHORTCUT s '
                          'JOIN ZSHORTCUTACTIONS a ON s.ZACTIONS=a.Z_PK '
                          'WHERE s.ZNAME IN (?,?,?,?,?)', names).fetchall()
    return [(name, actions_from(blob)) for name, blob in rows if blob]


def text_value(x):
    if isinstance(x, str):
        return x
    if isinstance(x, dict) and x.get('WFSerializationType') == 'WFTextTokenString':
        return x.get('Value', {}).get('string', '')
    return ''


def is_command(t):
    return isinstance(t, str) and (t in ('OPEN', 'STATUS') or
        t.startswith(('OPEN|', 'GRANT|', 'CLOSE|', 'EXPIRE|', 'LAUNCH|')))


def candidate_paths(params, command_ids, sample):
    """Recognize a real text input by its marker, or reference to a command Text action."""
    def visit(v, path=()):
        if not path:
            for k, child in v.items():
                if k not in ('UUID', 'AppIntentDescriptor', 'CustomOutputName'):
                    yield from visit(child, (k,))
            return
        if isinstance(v, dict):
            st = v.get('WFSerializationType')
            if st == 'WFTextTokenAttachment':
                data = v.get('Value', {})
                if not sample and data.get('Type') == 'ActionOutput' and data.get('OutputUUID') in command_ids:
                    yield path, 'attachment'
                return
            if st == 'WFTextTokenString':
                data = v.get('Value', {})
                s = data.get('string', '')
                refs = list(data.get('attachmentsByRange', {}).values())
                match = (s == MARKER and not refs) if sample else (
                    is_command(s) or (s == '\ufffc' and len(refs) == 1 and refs[0].get('OutputUUID') in command_ids))
                if match:
                    yield path, 'string'
                return
            for k, child in v.items():
                yield from visit(child, path + (k,))
        elif isinstance(v, list):
            for i, child in enumerate(v):
                yield from visit(child, path + (i,))
        elif isinstance(v, str) and (v == MARKER if sample else is_command(v)):
            yield path, 'string'
    return list(visit(params))


def string_token(attachment):
    return {'WFSerializationType': 'WFTextTokenString', 'Value': {
        'string': '\ufffc', 'attachmentsByRange': {'{0, 1}': copy.deepcopy(attachment['Value'])}}}


def is_scriptable(action):
    ident = action.get(ID, '')
    return ident.startswith('dk.simonbs.Scriptable.') or any(
        isinstance(v, str) and v == 'dk.simonbs.Scriptable'
        for _, v in walk(action.get(PARAMS, {}).get('AppIntentDescriptor', {})))


def choose_template(workflows):
    samples = [(name, acts) for name, acts in workflows if name == SAMPLE]
    pool = workflows
    found = []
    for name, acts in pool:
        sample = name == SAMPLE
        cmd_ids = {a.get(PARAMS, {}).get('UUID') for a in acts
                   if a.get(ID) == 'is.workflow.actions.gettext' and
                   is_command(text_value(a.get(PARAMS, {}).get('WFTextActionText')))} - {None}
        for a in acts:
            if not is_scriptable(a):
                continue
            p = a.get(PARAMS, {})
            if not isinstance(p, dict):
                continue
            # Old SiriKit actions are not a migration template. The new action
            # must either have a new ID or changed App Intent metadata/schema.
            ident = a.get(ID, '')
            if ident in (LEGACY, 'dk.simonbs.Scriptable.RunScriptIntent',
                         'dk.simonbs.Scriptable.RunScriptWithArgumentsIntent',
                         'dk.simonbs.Scriptable.RunScriptInlineIntent'):
                if not p.get('AppIntentDescriptor') or 'fileName' in p:
                    continue
            names = [v for _, v in walk(p) if isinstance(v, str)]
            # Existing IG workflows must explicitly identify the saved engine.
            # The explicitly created sample is allowed to use an opaque entity ID.
            if not sample and not any(v in ('IG Gate Engine', 'IG Gate Engine.js') for v in names):
                continue
            paths = candidate_paths(p, cmd_ids, sample)
            if len(paths) != 1:
                continue
            path, kind = paths[0]
            clean = copy.deepcopy(a)
            replace_path(clean[PARAMS], path, '__IG_GATE_INPUT__')
            # Reject any other references to the damaged workflow or a dynamic
            # script selection. Only the command input is allowed to be dynamic.
            if any((isinstance(v, dict) and (v.get('OutputUUID') or
                     v.get('Type') in ('ActionOutput', 'Variable', 'ExtensionInput')))
                   for _, v in walk(clean)):
                continue
            found.append((name, a, path, kind))
    if not found:
        raise ValueError('No usable NEW Scriptable action found. See INSTALLAZIONE.md.')
    # Prefer a valid explicit sample when available; otherwise reuse installed 3.3 actions.
    explicit = [x for x in found if x[0] == SAMPLE]
    if explicit: found = explicit
    signatures = {(a[ID], path) for _, a, path, _ in found}
    if len(signatures) != 1:
        raise ValueError('Different new Scriptable actions found. Create the dedicated sample (see INSTALLAZIONE.md).')
    # Prefer a real magic-variable attachment to a literal sample if possible.
    return sorted(found, key=lambda c: c[3] != 'attachment')[0]


def migrate_workflow(source, template):
    _, action, path, kind = template
    w = copy.deepcopy(source)
    changed = 0
    for i, old in enumerate(w['WFWorkflowActions']):
        if old.get(ID) != LEGACY:
            continue
        new = copy.deepcopy(action)
        p = new[PARAMS]
        oldp = old[PARAMS]
        token = oldp['parameter']
        replace_path(p, path, token if kind == 'attachment' else string_token(token))
        p['UUID'] = oldp['UUID']
        # Retain the actual Apple/Scriptable action encoding, but make its
        # output name match the original 3.2 workflow's downstream references.
        p['CustomOutputName'] = 'Output'
        for k, v in list(p.items()):
            if k.lower().replace('_', '').replace('-', '') in (
                 'openwhenrun', 'runinapp', 'showwhenrun', 'allowlongrunning') and isinstance(v, (bool, int)):
                p[k] = False
        w['WFWorkflowActions'][i] = new
        changed += 1
    return w, changed


def validate(w, original):
    a = w['WFWorkflowActions']; old = original['WFWorkflowActions']
    assert len(a) == len(old)
    assert w['WFWorkflowImportQuestions'] == original['WFWorkflowImportQuestions']
    seen = set()
    stack = []
    for i, (step, orig) in enumerate(zip(a, old)):
        if orig[ID] != LEGACY:
            assert step == orig, f'Unrelated block changed at {i}'
        else:
            assert step[PARAMS]['UUID'] == orig[PARAMS]['UUID']
            assert is_scriptable(step)
            assert step[PARAMS]['UUID'] not in seen
        if step[ID] in ('is.workflow.actions.conditional','is.workflow.actions.choosefrommenu'):
            p=step[PARAMS]; group=p['GroupingIdentifier']; mode=p['WFControlFlowMode']
            if mode==0: stack.append((step[ID],group))
            else:
                assert stack and stack[-1]==(step[ID],group), f'Invalid control flow at {i}'
                if mode==2: stack.pop()
        for _, v in walk(step):
            if isinstance(v, dict) and v.get('OutputUUID'):
                assert v['OutputUUID'] in seen, f'Invalid forward/missing reference in block {i}'
        uid = step.get(PARAMS, {}).get('UUID')
        if uid:
            assert uid not in seen
            seen.add(uid)
    assert not stack, 'Unclosed control-flow block'
    for question in w['WFWorkflowImportQuestions']:
        assert question['ParameterKey'] in a[question['ActionIndex']][PARAMS]


def canonical_focus(text):
    return {'daylife':'DayLife','studio':'Studio','sonno':'Sonno','sleep':'Sonno','ig timer':'IG TIMER'}.get(str(text).strip().casefold())


def installed_focus_bindings(workflows):
    candidates = {}
    for name, acts in workflows:
        if name == SAMPLE: continue
        for a in acts:
            if a.get(ID) != 'is.workflow.actions.dnd.set': continue
            mode = a.get(PARAMS,{}).get('FocusModes')
            if not isinstance(mode,dict): continue
            identifier = mode.get('Identifier')
            label = canonical_focus(mode.get('DisplayString',''))
            if not label or not isinstance(identifier,str) or not identifier or identifier == 'com.apple.donotdisturb.mode.default': continue
            candidates.setdefault(label,{})[identifier] = mode
    bindings = {k:next(iter(v.values())) for k,v in candidates.items() if len(v)==1}
    # Never silently reuse one Focus entity as two different modes.
    ids = [v['Identifier'] for v in bindings.values()]
    return {k:v for k,v in bindings.items() if ids.count(v['Identifier'])==1}


def bind_focus(source, bindings):
    result=copy.deepcopy(source)
    remaining=[]
    for q in result['WFWorkflowImportQuestions']:
        label = q['Text'].removeprefix('Select the Focus mode: ').removesuffix('.')
        if label.startswith('Sonno / Sleep'): label='Sonno'
        if q['ParameterKey']=='FocusModes' and label in bindings:
            result['WFWorkflowActions'][q['ActionIndex']][PARAMS]['FocusModes']=copy.deepcopy(bindings[label])
        else: remaining.append(q)
    result['WFWorkflowImportQuestions']=remaining
    return result


def prepare(workflows, output):
    template = choose_template(workflows)
    bindings = installed_focus_bindings(workflows)
    print("Reused verified Focus labels:", ", ".join(sorted(bindings)) or "none (import questions will be shown)")
    output.mkdir(parents=True, exist_ok=True)
    total = 0
    built = []
    for name in NAMES:
        source = plistlib.loads((ROOT / 'sources' / (name + '.plist')).read_bytes())
        source = bind_focus(source, bindings)
        new, count = migrate_workflow(source, template)
        validate(new, source)
        total += count
        data = plistlib.dumps(new, fmt=plistlib.FMT_BINARY, sort_keys=False)
        assert plistlib.loads(data) == new
        built.append((name, data))
    assert total == 5
    # No outputs are written unless every shortcut passed validation.
    for name, data in built:
        (output / (name + '.shortcut')).write_bytes(data)
    print('Template:', template[0])
    print('Action:', template[1][ID])
    print('Validated: 5 Scriptable calls; all other blocks match the 3.4.0 sources.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--database', type=pathlib.Path, default=pathlib.Path.home()/'Library/Shortcuts/Shortcuts.sqlite')
    ap.add_argument('--sample', type=pathlib.Path, help='Optional unsigned plist/shortcut of the dedicated sample')
    ap.add_argument('--output', type=pathlib.Path, default=ROOT/'build')
    args = ap.parse_args()
    try:
        workflows = [(SAMPLE, actions_from(args.sample.read_bytes()))] if args.sample else db_workflows(args.database)
        prepare(workflows, args.output)
    except (OSError, sqlite3.Error, ValueError, AssertionError, plistlib.InvalidFileException) as e:
        print('Preparation stopped:', e, file=sys.stderr)
        print('No installation performed. Check INSTALLAZIONE.md.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
