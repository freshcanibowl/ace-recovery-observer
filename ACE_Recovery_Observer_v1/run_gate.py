import hashlib,json,pathlib,sys,subprocess
root=pathlib.Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
for name,expected in manifest.items():
    f=root/name
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=expected:
        sys.exit('INTEGRITY_FAIL: '+name)
print('INTEGRITY_PASS',flush=True)
code="""import sys,unittest
mode=sys.argv[1]; expected=int(sys.argv[2])
s=unittest.defaultTestLoader.discover('.',pattern='test_*.py') if mode=='discover' else unittest.defaultTestLoader.loadTestsFromName(mode)
if s.countTestCases()!=expected: sys.exit('TEST_COUNT_FAIL')
r=unittest.TextTestRunner(stream=sys.stdout,verbosity=2).run(s)
sys.exit(0 if r.wasSuccessful() and r.testsRun==expected and not (r.skipped or r.expectedFailures or r.unexpectedSuccesses) else 1)
"""
for folder,mode,count in [(root,'discover',126),(root/'legacy','discover',2),(root,'redteam_probe',8),(root,'trust_probe',7),(root,'authority_probe',3)]:
    if subprocess.run([sys.executable,'-c',code,mode,str(count)],cwd=folder).returncode:
        sys.exit('BUILD07_7_GATE=FAIL')
print('BUILD07_7_GATE=PASS; 146/146',flush=True)
