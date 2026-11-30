import hashlib, json, pathlib, platform, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parent
def sha(b): return hashlib.sha256(b).hexdigest()
pinbytes = (root / "RECOVERY_INPUTS.json").read_bytes()
pins = json.loads(pinbytes)
for name,h in pins.items():
    if sha((root/name).read_bytes()) != h:
        sys.exit("STOP_INPUT_MISMATCH: " + name)
output = pathlib.Path(tempfile.mkdtemp(prefix="recovery_review_", dir=root))
r = subprocess.run([sys.executable,"probe_recovery_observer.py"], cwd=root,
                   capture_output=True, timeout=60)
log = r.stdout + b"\n--- STDERR ---\n" + r.stderr
(output/"observer_tests.log").write_bytes(log)
unchanged = all(sha((root/n).read_bytes()) == h for n,h in pins.items())
passed = r.returncode == 0 and unchanged
receipt = {"python":sys.version,"executable":sys.executable,"platform":platform.platform(),
 "source_set_sha256":sha(pinbytes),"log_sha256":sha(log),"exit_code":r.returncode,
 "inputs_unchanged":unchanged,"engineering_gate":"PASS" if passed else "FAIL",
 "recovery_authorized":False,"replay_authorized":False,"release_gate":"NO_GO"}
(output/"RECOVERY_REVIEW_RECEIPT.json").write_text(json.dumps(receipt,indent=2))
print(log.decode(errors="replace"))
print("RECOVERY_OBSERVER_GATE="+receipt["engineering_gate"])
print("RECOVERY_AUTHORIZED=false; RELEASE_GATE=NO_GO")
print("EVIDENCE_DIRECTORY="+str(output))
sys.exit(0 if passed else 1)
