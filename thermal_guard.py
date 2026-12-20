#!/usr/bin/env python3
"""macOS thermal warning watchdog; no Celsius sensor claims."""
import argparse
import subprocess
import time
import re
import sys

def parse_thermal(text):
    for line in text.lower().splitlines():
        if "thermal warning level" in line and "no thermal warning" not in line and "not been recorded" not in line:
            return True
        match=re.search(r"cpu[_ ]speed[_ ]limit\s*=\s*(\d+)",line)
        if match and int(match.group(1))<80:
            return True
    return False

def read_thermal():
    p=subprocess.run(["/usr/bin/pmset","-g","therm"],capture_output=True,text=True,timeout=4)
    if p.returncode or not p.stdout.strip():
        return None
    return parse_thermal(p.stdout)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seconds",type=int,default=10)
    p.add_argument("--apply",action="store_true",help="Terminate only the launched child on sustained warning")
    p.add_argument("command",nargs=argparse.REMAINDER)
    a=p.parse_args()
    if a.seconds<2: p.error("Minimum 2 seconds")
    if sys.platform!="darwin": p.error("macOS required")
    command=a.command[1:] if a.command[:1]==["--"] else a.command
    if a.apply and not command: p.error("--apply requires a child command")
    child=subprocess.Popen(command) if command else None
    hot=None
    try:
        while child is None or child.poll() is None:
            try: warning=read_thermal()
            except (OSError,subprocess.TimeoutExpired): warning=None
            now=time.monotonic()
            if warning is True:
                if hot is None: hot=now
                if now-hot>=a.seconds:
                    print("Sustained thermal warning",flush=True)
                    if a.apply and child and child.poll() is None:
                        child.terminate()
                        try: child.wait(timeout=10)
                        except subprocess.TimeoutExpired: print("Child did not exit after SIGTERM",file=sys.stderr)
                        return 2
                    hot=now
            else:
                hot=None
                if warning is None: print("Thermal state unavailable",file=sys.stderr,flush=True)
            time.sleep(2)
        return child.returncode
    except KeyboardInterrupt:
        if child and child.poll() is None: child.terminate()
        return 130

if __name__=="__main__": raise SystemExit(main())
