"""Synthetic schema fixtures; these do not represent verified Scriptable 1.8.2 metadata."""
import copy
import pathlib
import plistlib
import sqlite3
import tempfile
import unittest
import prepare as m


def fixture(style='attachment'):
    base = plistlib.loads((m.ROOT/'sources'/'IG · Open.plist').read_bytes())
    command, legacy = base['WFWorkflowActions'][2:4]
    input_token = copy.deepcopy(legacy[m.PARAMS]['parameter'])
    # Intentionally fictional identifiers/keys, used only to test generic migration.
    p = {'script': {'displayString':'IG Gate Engine','identifier':'fixture-entity'},
         'inputKind': 'Text', 'OpenWhenRun': True, 'AllowLongRunning': True,
         'AppIntentDescriptor': {'BundleIdentifier':'dk.simonbs.Scriptable','AppIntentIdentifier':'FixtureNewIntent'},
         'UUID':'FIXTURE-UUID', 'textValue': input_token}
    a = {m.ID:'dk.simonbs.Scriptable.FixtureNewIntent',m.PARAMS:p}
    if style == 'literal':
        p['textValue']=m.MARKER
        return [(m.SAMPLE,[a])]
    if style == 'nested':
        p['textValue']={'variant':'Text','value':m.string_token(input_token)}
    return [('IG · Open',[command,a])]

class Tests(unittest.TestCase):
    def test_three_encodings(self):
        for style in ('attachment','literal','nested'):
            with self.subTest(style=style), tempfile.TemporaryDirectory() as tmp:
                m.prepare(fixture(style),pathlib.Path(tmp))
                self.assertEqual(len(list(pathlib.Path(tmp).glob('*.shortcut'))),4)
                for name in m.NAMES:
                    w=plistlib.loads((pathlib.Path(tmp)/(name+'.shortcut')).read_bytes())
                    original=plistlib.loads((m.ROOT/'sources'/(name+'.plist')).read_bytes())
                    m.validate(w,original)
                    for step in w['WFWorkflowActions']:
                        if step[m.ID]=='dk.simonbs.Scriptable.FixtureNewIntent':
                            self.assertFalse(step[m.PARAMS]['OpenWhenRun'])
                            self.assertFalse(step[m.PARAMS]['AllowLongRunning'])
                            self.assertEqual(step[m.PARAMS]['script']['identifier'],'fixture-entity')
    def test_legacy_rejected(self):
        w=plistlib.loads((m.ROOT/'sources'/'IG · Open.plist').read_bytes())
        with self.assertRaises(ValueError): m.choose_template([('IG · Open',w['WFWorkflowActions'])])
    def test_damaged_ref_rejected(self):
        w=fixture(); w[0][1][1][m.PARAMS]['textValue']['Value']['OutputUUID']='MISSING'
        with self.assertRaises(ValueError): m.choose_template(w)
    def test_other_dynamic_parameter_rejected(self):
        w=fixture(); w[0][1][1][m.PARAMS]['another']=copy.deepcopy(w[0][1][1][m.PARAMS]['textValue'])
        with self.assertRaises(ValueError): m.choose_template(w)
    def test_empty_rejected(self):
        with self.assertRaises(ValueError): m.choose_template([])
    def test_local_database_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp)/'Shortcuts.sqlite'
            db=sqlite3.connect(path)
            db.executescript('CREATE TABLE ZSHORTCUT(ZNAME, ZACTIONS); CREATE TABLE ZSHORTCUTACTIONS(Z_PK,ZDATA);')
            db.execute('INSERT INTO ZSHORTCUT VALUES (?,1)',('IG · Open',))
            db.execute('INSERT INTO ZSHORTCUTACTIONS VALUES (1,?)',(plistlib.dumps(fixture()[0][1],fmt=plistlib.FMT_BINARY),))
            db.execute('INSERT INTO ZSHORTCUT VALUES (?,2)',('Unrelated private shortcut',))
            db.execute('INSERT INTO ZSHORTCUTACTIONS VALUES (2,?)',(b'not even a plist',))
            db.commit(); db.close()
            original=path.read_bytes()
            w=m.db_workflows(path)
            self.assertEqual(len(w),1)
            m.prepare(w,pathlib.Path(tmp)/'out')
            self.assertEqual(original,path.read_bytes())

    def test_focus_reuse_bilingual_and_no_wrong_placeholder(self):
        w=fixture()
        modes=[('DayLife','custom.day'),('Studio','custom.study'),('Sleep','system.sleep'),('IG TIMER','custom.timer')]
        for label,identifier in modes:
            w[0][1].append({m.ID:'is.workflow.actions.dnd.set',m.PARAMS:{'FocusModes':{'Identifier':identifier,'DisplayString':label}}})
        b=m.installed_focus_bindings(w)
        self.assertEqual(b['Sonno']['Identifier'],'system.sleep')
        with tempfile.TemporaryDirectory() as tmp:
            m.prepare(w,pathlib.Path(tmp))
            for name in m.NAMES:
                built=plistlib.loads((pathlib.Path(tmp)/(name+'.shortcut')).read_bytes())
                self.assertEqual(built['WFWorkflowImportQuestions'],[])
                ids={a[m.PARAMS]['FocusModes']['Identifier'] for a in built['WFWorkflowActions'] if a[m.ID]=='is.workflow.actions.dnd.set'}
                self.assertEqual(ids, {i for _,i in modes})
    def test_conflicting_focus_bindings_require_import_question(self):
        w=fixture()
        for label,identifier in [('Sleep','a'),('Sonno','b'),('Studio','same'),('DayLife','same'),('IG TIMER','com.apple.donotdisturb.mode.default')]:
            w[0][1].append({m.ID:'is.workflow.actions.dnd.set',m.PARAMS:{'FocusModes':{'Identifier':identifier,'DisplayString':label}}})
        self.assertEqual(m.installed_focus_bindings(w),{})
    def test_invalid_sample_falls_back_to_installed_action(self):
        w=fixture()+[(m.SAMPLE,[])]
        self.assertEqual(m.choose_template(w)[0],'IG · Open')

if __name__=='__main__': unittest.main(verbosity=2)
