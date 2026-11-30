import hashlib,json,pathlib,sys,unittest,os
root=pathlib.Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text())
for name,digest in manifest.items():
 p=root/name
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
  sys.exit('INTEGRITY_FAIL: '+name)
print('INTEGRITY_PASS',flush=True)
for folder,expected in [(root,98),(root/'legacy',2)]:
 os.chdir(folder)
 sys.path.insert(0,str(folder))
 suite=unittest.defaultTestLoader.discover(str(folder),pattern='test_*.py')
 count=suite.countTestCases()
 if count!=expected: sys.exit(f'TEST_COUNT_FAIL: {count} expected {expected}')
 result=unittest.TextTestRunner(verbosity=2,stream=sys.stdout).run(suite)
 if not result.wasSuccessful() or result.testsRun!=expected or result.skipped or result.expectedFailures or result.unexpectedSuccesses: sys.exit('TEST_FAIL')
 sys.path.pop(0)
print('WINDOWS_OR_LOCAL_TEST_GATE=PASS; 100/100',flush=True)
