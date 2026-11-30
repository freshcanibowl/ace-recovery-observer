import unittest, hmac, hashlib
from datetime import date
from dataclasses import replace
from registry import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.e=Evidence('fixture','1','final','adult','MY','Fictional observation only',True,'author','fixture:1')
        self.r=Registry({'reviewer':b'test-only','author':b'author-test'})
        self.r.ingest(self.e); self.day=date(2026,11,27)
    def review(self,e=None,**kw):
        p=dict(digest=(e or self.e).digest(),reviewer='reviewer',decision='approve',purpose='synthetic_research',issued='2026-11-01',expires='2026-12-01');p.update(kw)
        return dict(payload=p,signature=hmac.new(self.r.keys.get(p['reviewer'],b'unknown'),canonical(p),hashlib.sha256).hexdigest())
    def check(self,e=None,r=None,scope='adult',jurisdiction='MY',purpose='synthetic_research'):
        return self.r.check(e or self.e,self.review() if r is None else r,scope,jurisdiction,self.day,purpose)
    def test_valid(self): self.assertEqual(self.check(),'ALLOW_SYNTHETIC_ONLY')
    def test_real(self): self.assertEqual(self.check(replace(self.e,synthetic=False)),'DENY_DATA')
    def test_purpose(self): self.assertEqual(self.check(purpose='treatment'),'DENY_DATA')
    def test_tamper(self): self.assertEqual(self.check(replace(self.e,content='changed')),'DENY_RECORD')
    def test_revoke(self):
        self.r.revoked.add(('fixture','1'));self.assertEqual(self.check(),'DENY_RECORD')
    def test_conflict(self):
        self.r.conflicts.add('fixture');self.assertEqual(self.check(),'DENY_CONFLICT')
    def test_draft(self):
        e=replace(self.e,version='2',publication='draft');self.r.ingest(e);self.assertEqual(self.check(e),'DENY_PUBLICATION')
    def test_scope(self): self.assertEqual(self.check(scope='child'),'DENY_SCOPE')
    def test_country(self): self.assertEqual(self.check(jurisdiction='US'),'DENY_SCOPE')
    def test_self_review(self): self.assertEqual(self.check(r=self.review(reviewer='author')),'DENY_REVIEWER')
    def test_unknown_reviewer(self): self.assertEqual(self.check(r=self.review(reviewer='unknown')),'DENY_REVIEWER')
    def test_digest(self): self.assertEqual(self.check(r=self.review(digest='bad')),'DENY_REVIEW')
    def test_expired(self): self.assertEqual(self.check(r=self.review(expires='2026-11-27')),'DENY_DATE')
    def test_future(self): self.assertEqual(self.check(r=self.review(issued='2026-11-28')),'DENY_DATE')
    def test_forged(self):
        r=self.review();r['signature']='bad';self.assertEqual(self.check(r=r),'DENY_SIGNATURE')
    def test_missing(self): self.assertEqual(self.check(r={}),'DENY_MALFORMED')
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.r.ingest(self.e)
    def test_denied_review(self): self.assertEqual(self.check(r=self.review(decision='reject')),'DENY_REVIEW')
    def test_review_purpose(self): self.assertEqual(self.check(r=self.review(purpose='treatment')),'DENY_REVIEW')
    def test_cross_version(self):
        e=replace(self.e,version='2');self.r.ingest(e);self.assertEqual(self.check(e),'DENY_REVIEW')
