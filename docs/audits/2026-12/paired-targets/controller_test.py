"""Negative control against the unmodified Ithon producer. No Android build or target execution."""
from pathlib import Path
import csv, os, subprocess, sys, tempfile, hashlib, json, shutil
producer,source,targets,ithon=[Path(name).resolve(strict=True) for name in sys.argv[1:]]
for file,digest in [(producer,"6ef670c2b643444f6b22a5c8aa6590633b18254df76c21ef85538a0fbe4c7076"),
                    (source,"497e3322250b070c7f31c0991ea2cdc77ad3e9f4478b6bfd766dc239a6bcca47"),
                    (targets,"da36737ce477c70f3a557b3beaa6602f138b0fdb2d11bbc364d905a442e30bde")]:
    assert hashlib.sha256(file.read_bytes()).hexdigest()==digest, file
rows=list(csv.DictReader(targets.read_text().splitlines(),delimiter="\t"))
def double(path,code):
    path.write_text("#!"+sys.executable+"\nimport sys,shutil,os\n"+code)
    path.chmod(0o700)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    commands=root/"toolchains/llvm/prebuilt/linux-x86_64/bin"
    commands.mkdir(parents=True)
    (root/"source.properties").write_text("TEST FIXTURE, NO NDK\n")
    (commands/"llvm-strip").symlink_to("/usr/bin/strip")
    (commands/"llvm-readelf").symlink_to("/usr/bin/readelf")
    double(root/"ick-fixture", """if sys.argv[1:]==['-dumpmachine']:
    print("aarch64-linux-gnu")
    sys.exit(0)
print("CONTROL input read failed, no compilation attempted",file=sys.stderr)
sys.exit(17)
""")
    for row in rows:
        double(commands/(row["ndk_target"]+row["api"]+"-clang"), """dest=sys.argv[sys.argv.index("-o")+1]
if os.environ["TEST_CASE"]=="nonelf":
    open(dest,"wb").write(b"invalid")
else:
    shutil.copyfile("/usr/bin/true",dest)
""")
    lines=targets.read_text().splitlines()
    reverse=root/"reversed.tsv"
    reverse.write_text("\n".join([lines[0],lines[2],lines[1]])+"\n")
    for case in ("reversed","nonelf","wrong-machine"):
        output=root/case
        cmd=[str(ithon),str(producer),"--source",str(source),"--source-revision","05d99dd12744dfa995b5de07ff14edb53052c66c",
             "--targets",str(reverse if case=="reversed" else targets),"--targets-revision","7427a776a1fa689a6764478b572e270496768711",
             "--ndk",tmp,"--ick",str(root/"ick-fixture"),"--ick-revision","CONTROL_ONLY","--output",str(output)]
        env=dict(os.environ,ITHON_PYTHON=sys.executable,ITHON_ENTRYPOINT=str(ithon),ITHON_CHECK_RECEIPT=str(root/"ithon.jsonl"),TEST_CASE=case,LC_ALL="C")
        r=subprocess.run(cmd,env=env,text=True,capture_output=True,timeout=60,cwd=producer.parent)
        complete=output/"COMPLETE.txt"
        if case!="wrong-machine":
            marker="PAIRED_TARGET_ORDER" if case=="reversed" else "STRIP"
            assert r.returncode and marker in r.stderr and not complete.exists(), r.stderr
            print(case,"rejected",marker)
            continue
        assert r.returncode==0,r.stderr
        report=json.loads((output/"build.json").read_text())
        print(case,report["acceptance"],complete.read_text().strip().replace("\n"," "))
        assert "paired-cross-build=PASS" in complete.read_text()
        for target in report["targets"]:
            name=target['device']
            elf=(output/(name+"-elf.txt")).read_text()
            assert "X86-64" in elf
            assert "NOT_RUN"==target["physical_runtime"]
            print(name,"declared",target["abi"],"observed",*[s.strip() for s in elf.splitlines() if 'Machine:' in s or 'interpreter:' in s])
            if name=="MIRO_C67":
                err=(output/(name+"-ick-attempt.txt")).read_text().splitlines()[-1]
                print("fixture:",err)
                print("reported:",target["ick_gap"])
                assert "input read failed" in err and "Bionic" in target["ick_gap"]
        assert report["targets"][0]["sha256"]==report["targets"][1]["sha256"]
        print("Same x86-64 bytes for both devices. No produced output executed.")
