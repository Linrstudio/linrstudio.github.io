"""生成全部试跑代码并真实运行，记录结果。

用法：./venv/bin/python run_tests.py
输出：generated/<name>.py、verification-results.json、verification-log.md
"""
import json
import subprocess
import sys
from pathlib import Path

from codegen import generate, load_ir

HERE = Path(__file__).parent
GEN = HERE / "generated"
GEN.mkdir(exist_ok=True)

CASES = [
    "day08_overview",
    "day09_data_layer",
    "day09_review",
    "day10_router",
]


def main() -> int:
    results = []
    for name in CASES:
        ir = load_ir(str(HERE / "ir" / f"{name}.json"))
        code = generate(ir)
        target = GEN / f"{name}.py"
        target.write_text(code, encoding="utf-8")
        proc = subprocess.run(
            [str(HERE / "venv" / "bin" / "python"), str(target)],
            capture_output=True, text=True, timeout=120,
        )
        stdout = proc.stdout
        stderr = proc.stderr[-2000:] if proc.stderr else ""
        markers = ir.get("expect_markers", [])
        missing = [m for m in markers if m not in stdout]
        order_ok = True
        order = ir.get("expect_order", [])
        if order:
            positions = [stdout.find(m) for m in order]
            order_ok = all(p >= 0 for p in positions) and positions == sorted(positions)
        passed = proc.returncode == 0 and not missing and order_ok
        results.append({
            "name": name,
            "course": ir["course"],
            "exit_code": proc.returncode,
            "passed": passed,
            "missing_markers": missing,
            "order_ok": order_ok,
            "stdout": stdout,
            "stderr": stderr,
            "generated_file": str(target),
        })
        status = "PASS" if passed else "FAIL"
        print(f"{status}  {name}  (exit={proc.returncode}, missing={missing}, order_ok={order_ok})")

    (HERE / "verification-results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# 画布代码生成验证记录", ""]
    for r in results:
        lines.append(f"## {r['name']} — {'通过' if r['passed'] else '失败'}")
        lines.append(f"- 课程来源：{r['course']}")
        lines.append(f"- 退出码：{r['exit_code']}")
        lines.append(f"- 生成文件：{r['generated_file']}")
        lines.append("")
        lines.append("```")
        lines.append(r["stdout"].rstrip())
        if r["stderr"]:
            lines.append("--- stderr ---")
            lines.append(r["stderr"].rstrip())
        lines.append("```")
        lines.append("")
    (HERE / "verification-log.md").write_text("\n".join(lines), encoding="utf-8")
    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
