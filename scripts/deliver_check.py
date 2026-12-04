
import subprocess, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PY = sys.executable
S = r"I:\Deepseek\生信纯AI分析\_内部过程\scripts"
checks = [("数字校验", "check_facts.py"), ("结构校验", "check_structure.py")]
fail = 0
print("=" * 60)
print("交付前自检")
print("=" * 60)
for name, script in checks:
    p = os.path.join(S, script)
    r = subprocess.run([PY, p], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "").strip()
    ok = r.returncode == 0
    print(f"\n[{name}] {'PASS' if ok else 'FAIL'}")
    print(out[-1200:] if out else "(no output)")
    if not ok:
        fail += 1
print("\n" + "=" * 60)
print("总体:", "PASS —— 可交付" if fail == 0 else f"FAIL —— {fail} 项未通过，不可交付")
print("=" * 60)
sys.exit(1 if fail else 0)