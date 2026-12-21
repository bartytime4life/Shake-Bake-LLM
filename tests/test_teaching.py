import contextlib
import copy
import io
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from shake_bake.contracts import Refusal
from shake_bake.lab_cli import main
from shake_bake.teaching import TeachingStore
from shake_bake.text_prepare import input_identity

HUMAN = {"kind":"human", "name":"synthetic owner"}
MODEL = {"kind":"model", "name":"synthetic model; identity is a recorded claim"}
CASE = {"input":{"text":"Keep exact source. Résumé 世界", "attachments":[{"name":"sample.py", "text":"\ufeffdef sample(values):\r\n\treturn values[:2]  \r\n"}]},
        "criteria":["Keep signature and exact evidence"], "split":"development"}
PRESET = {"design":"platform_text_v3", "settings":{"num_ctx":8192}, "notes":"Stored data; not automatically applied"}


@unittest.skipUnless(os.name == "posix", "Private store foundation currently requires POSIX")
class TeachingStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/"private"
        self.store = TeachingStore(self.path, create=True)
        self.addCleanup(lambda:self.store.close())
        self.case = self.store.save_revision("case", CASE, origin=HUMAN)
        self.preset = self.store.save_revision("preset", PRESET, origin=HUMAN)

    def report(self, **changes):
        payload = {"input_sha256":input_identity(CASE["input"]),"outcome":"completed",
                   "identity":{"provider":"synthetic", "model":"test", "digest":"a"*64, "runtime":"synthetic-v1", "source":"synthetic-build"},
                   "outgoing":"Exact synthetic outgoing", "response":"Unverified synthetic response", "usage":{"input_tokens":None,"output_tokens":12},
                   "timing":{"wall_seconds":.25, "correction_seconds":None}, "failure":None}
        return {**payload, **changes}

    def attempt(self, key="a"*32, **changes):
        return self.store.record_attempt(key, self.case, self.preset, self.report(**changes), origin=MODEL)

    def proposal(self, target=None, cites=None):
        updated = copy.deepcopy(CASE)
        updated["criteria"].append("Check nonpositive boundary behavior")
        return {"target_id":target or self.case,"proposed_payload":updated,"rationale":"Synthetic improvement for owner review", "cited_attempt_ids":cites or []}

    def test_exact_source_and_lineage_survive_restart(self):
        next_id = self.store.save_revision("case", CASE, origin=HUMAN, parent=self.case)
        self.store.close()
        self.store = TeachingStore(self.path)
        result = self.store.get_revision(next_id)
        self.assertEqual(result["payload"], CASE)
        self.assertEqual((result["parent"],result["revision"],result["family"]),(self.case,2,self.case))
        self.assertEqual(result["payload"]["input"]["attachments"][0]["text"].encode(), CASE["input"]["attachments"][0]["text"].encode())

    def test_attempt_key_deduplicates_only_identical_record(self):
        first = self.attempt()
        self.assertEqual(self.attempt(),first)
        with self.assertRaisesRegex(Refusal,"lab_attempt_conflict"):
            self.attempt(response="Different response")
        self.assertEqual(len(self.store.export()["tables"]["attempts"]),1)

    def test_failure_and_unknown_usage_are_retained(self):
        self.attempt(outcome="timed_out",response=None,usage=None,failure="Synthetic timeout")
        record = self.store.export()["tables"]["attempts"][0]["payload"]
        self.assertEqual(record["outcome"],"timed_out")
        self.assertIsNone(record["usage"])
        self.assertIsNone(record["timing"]["correction_seconds"])

    def test_attempt_must_match_exact_case_and_reference_kinds(self):
        with self.assertRaisesRegex(Refusal,"lab_attempt_input_mismatch"):
            self.attempt(input_sha256="b"*64)
        with self.assertRaisesRegex(Refusal,"lab_reference_kind_mismatch"):
            self.store.record_attempt("a"*32,self.preset,self.case,self.report(),origin=MODEL)
        self.assertEqual(self.store.export()["tables"]["attempts"],[])

    def test_model_contribution_stays_pending_until_separate_review(self):
        run = self.attempt()
        proposal = self.store.contribute(self.proposal(cites=[run]),origin=MODEL)
        self.assertEqual(self.store.export()["tables"]["decisions"],[])
        self.assertEqual(self.store.get_revision(self.case)["payload"],CASE)
        decision = self.store.review(proposal,"accept",reviewer="synthetic owner",reason="Reviewed against fixture")
        revised = self.store.get_revision(decision["revision_id"])
        self.assertEqual(revised["revision"],2)
        self.assertEqual(revised["parent"],self.case)
        self.assertEqual(len(revised["payload"]["criteria"]),2)
        self.assertEqual(len(self.store.export()["tables"]["contributions"]),1)
        with self.assertRaisesRegex(Refusal,"lab_already_reviewed"):
            self.store.review(proposal,"accept",reviewer="synthetic owner",reason="Duplicate")

    def test_imported_approval_field_is_refused(self):
        proposal = {**self.proposal(),"decision":"accept"}
        with self.assertRaisesRegex(Refusal,"lab_invalid_record"):
            self.store.contribute(proposal,origin=MODEL)
        self.assertEqual(self.store.export()["tables"]["contributions"],[])

    def test_stale_review_is_refused_without_rebasing(self):
        proposal = self.store.contribute(self.proposal(),origin=MODEL)
        self.store.save_revision("case",CASE,origin=HUMAN,parent=self.case)
        with self.assertRaisesRegex(Refusal,"lab_stale_revision"):
            self.store.review(proposal,"accept",reviewer="synthetic owner",reason="Now stale")
        self.assertEqual(self.store.export()["tables"]["decisions"],[])

    def test_failed_acceptance_rolls_back_created_revision(self):
        proposal = self.store.contribute(self.proposal(),origin=MODEL)
        original = self.store._insert_revision
        def interrupted(*args,**kwargs):
            original(*args,**kwargs)
            raise Refusal("synthetic_interruption")
        with patch.object(self.store,"_insert_revision",side_effect=interrupted):
            with self.assertRaisesRegex(Refusal,"synthetic_interruption"):
                self.store.review(proposal,"accept",reviewer="synthetic owner",reason="Interrupted")
        exported = self.store.export()["tables"]
        self.assertEqual(len(exported["revisions"]),2)
        self.assertEqual(exported["decisions"],[])
        self.assertEqual(len(exported["contributions"]),1)

    def test_rejection_retains_original_proposal(self):
        proposed = self.proposal()
        identifier = self.store.contribute(proposed,origin=MODEL)
        self.store.review(identifier,"reject",reviewer="synthetic owner",reason="Insufficient evidence")
        tables = self.store.export()["tables"]
        self.assertEqual(tables["contributions"][0]["payload"],proposed)
        self.assertEqual(tables["decisions"][0]["decision"],"reject")
        self.assertIsNone(tables["decisions"][0]["revision_id"])

    def test_reserved_cases_are_not_development_contributions_or_default_export(self):
        reserved = self.store.save_revision("case",{**CASE,"split":"reserved"},origin=HUMAN)
        with self.assertRaisesRegex(Refusal,"lab_reserved_case"):
            self.store.get_revision(reserved)
        with self.assertRaisesRegex(Refusal,"lab_reserved_case"):
            self.store.contribute(self.proposal(target=reserved),origin=MODEL)
        self.assertEqual(len(self.store.export()["tables"]["revisions"]),2)
        self.assertEqual(len(self.store.export(include_reserved=True)["tables"]["revisions"]),3)
        with self.assertRaisesRegex(Refusal,"lab_split_change_refused"):
            self.store.save_revision("case",{**CASE,"split":"reserved"},origin=HUMAN,parent=self.case)

    def test_observations_preserve_unknown_and_require_visual_evidence(self):
        attempt = self.attempt()
        metric = {"definition":"latency.total.v1", "kind":"measurement", "value":None,"unit":"seconds","source":"unknown", "notes":"Not observed", "artifact_sha256":None}
        self.store.record_observation(attempt,metric,origin=HUMAN)
        for invalid in (float("nan"),True,-1,10**400):
            with self.assertRaises(Refusal):
                self.store.record_observation(attempt,{**metric,"value":invalid},origin=HUMAN)
        with self.assertRaisesRegex(Refusal,"lab_visual_evidence_required"):
            self.store.record_observation(attempt,{**metric,"kind":"visual","value":"unknown"},origin=MODEL)
        self.assertIsNone(self.store.export()["tables"]["observations"][0]["payload"]["value"])

    def test_delete_family_removes_its_history_but_preserves_other_cases_and_presets(self):
        attempt = self.attempt()
        identifier = self.store.contribute(self.proposal(cites=[attempt]),origin=MODEL)
        revised = self.store.review(identifier,"accept",reviewer="synthetic owner",reason="Synthetic")
        other = self.store.save_revision("case",CASE,origin=HUMAN)
        result = self.store.delete_case_family(revised["revision_id"])
        self.assertFalse(result["other_copies_erased"])
        tables = self.store.export()["tables"]
        self.assertEqual({r["id"] for r in tables["revisions"]},{other,self.preset})
        for table in ("attempts","observations","contributions","citations","decisions"):
            self.assertEqual(tables[table],[])
        self.assertEqual(self.store.db.execute("PRAGMA foreign_key_check").fetchall(),[])

    def test_private_files_and_competing_connection(self):
        self.assertEqual((self.path.stat().st_mode & 0o777),(0o700))
        self.assertEqual(((self.path/'teaching.sqlite3').stat().st_mode & 0o777),(0o600))
        with self.assertRaisesRegex(Refusal,"lab_store_in_use"):
            TeachingStore(self.path)

    def test_unsafe_directory_symlink_and_source_location_are_refused(self):
        parent = Path(self.temp.name)
        unsafe = parent/'unsafe';unsafe.mkdir(mode=0o755)
        with self.assertRaisesRegex(Refusal,"lab_directory_must_be_private"):
            TeachingStore(unsafe,create=True)
        link = parent/'link';link.symlink_to(self.path,target_is_directory=True)
        with self.assertRaises(Refusal):TeachingStore(link)
        source = parent/'source';source.mkdir();(source/'.git').mkdir()
        with self.assertRaisesRegex(Refusal,"lab_store_inside_source"):
            TeachingStore(source/'store',create=True,source_roots=[source])
        plain=parent/'plain-source';plain.mkdir()
        with self.assertRaisesRegex(Refusal,"lab_store_inside_source"):
            TeachingStore(plain/'store',create=True,source_roots=[plain])

    def test_unknown_database_remains_byte_unchanged(self):
        path = Path(self.temp.name)/'foreign';path.mkdir(mode=0o700)
        db = path/'teaching.sqlite3'
        with sqlite3.connect(db) as connection:
            connection.execute('CREATE TABLE foreign_data(value TEXT)')
            connection.execute('INSERT INTO foreign_data VALUES (?)',('synthetic original',))
        db.chmod(0o600);before=db.read_bytes()
        with self.assertRaisesRegex(Refusal,"lab_unknown_schema"):
            TeachingStore(path)
        self.assertEqual(db.read_bytes(),before)

    def test_replaced_database_is_not_used(self):
        original=self.path/'teaching.sqlite3';renamed=self.path/'previous.sqlite3'
        original.rename(renamed);original.write_bytes(b'other synthetic bytes');original.chmod(0o600)
        with self.assertRaisesRegex(Refusal,"lab_store_replaced"):
            self.store.export()

    def test_malformed_deep_or_oversized_data_is_refused(self):
        for value in ({**CASE,"unknown":True},{**CASE,"criteria":[]},{**CASE,"input":{"text":"\ud800","attachments":[]}}):
            with self.assertRaises(Refusal):self.store.save_revision("case",value,origin=HUMAN)
        nested={};cursor=nested
        for _ in range(20):cursor['nested']={};cursor=cursor['nested']
        with self.assertRaises(Refusal):self.store.save_revision("preset",{**PRESET,"settings":nested},origin=HUMAN)
        with self.assertRaises(Refusal):self.attempt(response='x'*96001)

    def test_export_refuses_size_overflow_instead_of_truncating(self):
        self.attempt()
        with patch('shake_bake.teaching.MAX_EXPORT_BYTES',100):
            with self.assertRaisesRegex(Refusal,"lab_export_too_large"):self.store.export()

    def test_cli_import_requires_initialized_store_and_cannot_approve_proposal(self):
        self.store.close()
        file=Path(self.temp.name)/'proposal.json';file.write_text(json.dumps(self.proposal()))
        output=io.StringIO()
        with contextlib.redirect_stdout(output):
            status=main(['--store',str(self.path),'--source-root',str(Path(self.temp.name)/'inspected'),'contribute',str(file),'--origin-kind','model','--origin-name','synthetic'])
        self.assertEqual(status,0)
        self.assertEqual(json.loads(output.getvalue())['status'],'pending_review')
        self.store=TeachingStore(self.path)
        self.assertEqual(self.store.export()['tables']['decisions'],[])
        self.store.close()
        file.write_text('{"target_id":"x","target_id":"y"}')
        with contextlib.redirect_stdout(io.StringIO()) as captured:
            status=main(['--store',str(self.path),'--source-root',str(Path(self.temp.name)/'inspected'),'contribute',str(file),'--origin-kind','model','--origin-name','synthetic'])
        self.assertEqual(status,2)
        self.assertEqual(json.loads(captured.getvalue())['code'],'lab_duplicate_json_key')

    def test_symlink_or_hardlinked_database_is_refused(self):
        self.store.close()
        database=self.path/'teaching.sqlite3';saved=self.path/'saved.sqlite3';database.rename(saved)
        database.symlink_to(saved)
        with self.assertRaises(Refusal):TeachingStore(self.path)
        database.unlink();os.link(saved,database)
        with self.assertRaisesRegex(Refusal,'lab_file_must_be_private'):TeachingStore(self.path)

    def test_reserved_attempt_cannot_be_cited_by_development_preset_proposal(self):
        reserved=self.store.save_revision('case',{**CASE,'split':'reserved'},origin=HUMAN)
        attempt=self.store.record_attempt('b'*32,reserved,self.preset,self.report(),origin=MODEL)
        proposed={'target_id':self.preset,'proposed_payload':PRESET,'rationale':'Synthetic','cited_attempt_ids':[attempt]}
        with self.assertRaisesRegex(Refusal,'lab_reserved_case'):self.store.contribute(proposed,origin=MODEL)
        self.assertEqual(self.store.export()['tables']['attempts'],[])

    def test_closed_store_and_non_boolean_export_choice_are_refused(self):
        with self.assertRaises(Refusal):self.store.export(include_reserved='false')
        self.store.close()
        with self.assertRaisesRegex(Refusal,'lab_store_closed'):self.store.export()

    def test_cli_read_does_not_create_a_store(self):
        missing=Path(self.temp.name)/'not-initialized'
        with contextlib.redirect_stdout(io.StringIO()):
            status=main(['--store',str(missing),'--source-root',str(Path(self.temp.name)/'inspected'),'export'])
        self.assertNotEqual(status,0)
        self.assertFalse(missing.exists())


if __name__ == '__main__':
    unittest.main()
