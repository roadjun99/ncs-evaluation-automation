"""Static fallback code-validity checker (no gcc/javac available)."""
import json, re, os

SRC = r"C:/Users/길준균/Desktop/3-1학기/직능개훈/수업중활동_직능개훈/팀프로젝트_직능개훈/_workspace/h1/01_producer_writtensubj_v1.json"
OUT = r"C:/Users/길준균/Desktop/3-1학기/직능개훈/수업중활동_직능개훈/팀프로젝트_직능개훈/_workspace/h1/02_review_codevalidity_writtensubj_v1.json"
TMPDIR = r"C:/Users/길준균/Desktop/3-1학기/직능개훈/수업중활동_직능개훈/팀프로젝트_직능개훈/_workspace/h1/_tmp_codecheck"
os.makedirs(TMPDIR, exist_ok=True)

# Items where 'main' is intentionally absent (function module / JUnit test class)
NO_MAIN_OK = {"WS-MID-004", "WS-MID-010"}

def fill(template, blanks, variant=False):
    code = template
    for b in blanks:
        slot = b["slot"]
        ans = b["answer"]
        if variant and b.get("acceptable_variants"):
            ans = b["acceptable_variants"][0]
        pat = re.escape("___" + slot + "___")
        code = re.sub(pat, ans, code)
    return code

def balanced(code):
    pairs = {")":"(", "}":"{", "]":"["}
    stack = []
    for ch in code:
        if ch in "({[":
            stack.append(ch)
        elif ch in ")}]":
            if not stack or stack[-1] != pairs[ch]:
                return False, f"unbalanced near '{ch}'"
            stack.pop()
    return (len(stack) == 0), ("ok" if not stack else f"unclosed {stack}")

def check_c(code, item_id):
    errs = []
    if "#include <stdio.h>" not in code: errs.append("missing stdio.h")
    if "int main" not in code and item_id not in NO_MAIN_OK:
        errs.append("missing main")
    if code.count("{") != code.count("}"): errs.append("brace mismatch")
    ok, msg = balanced(code)
    if not ok: errs.append("paren/brace: " + msg)
    if "___" in code: errs.append("unfilled blank remaining")
    return errs

def check_java(code, item_id):
    errs = []
    if "public class" not in code and "class " not in code: errs.append("no class def")
    if "public static void main" not in code and item_id not in NO_MAIN_OK:
        errs.append("missing main")
    if code.count("{") != code.count("}"): errs.append("brace mismatch")
    ok, msg = balanced(code)
    if not ok: errs.append("paren/brace: " + msg)
    if "___" in code: errs.append("unfilled blank remaining")
    return errs

items = []
with open(SRC, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            items.append(json.loads(line))

per_item = []
fail_count = 0
for it in items:
    lang = it["language"]
    filled = fill(it["code_template"], it["blanks"], variant=False)
    filled_var = fill(it["code_template"], it["blanks"], variant=True)
    ext = {"C":"c", "Java":"java"}.get(lang, "txt")
    fname = os.path.join(TMPDIR, f"{it['item_id']}.{ext}")
    with open(fname, "w", encoding="utf-8") as f:
        f.write(filled)
    fname_var = os.path.join(TMPDIR, f"{it['item_id']}_variant.{ext}")
    with open(fname_var, "w", encoding="utf-8") as f:
        f.write(filled_var)

    if lang == "C":
        errs = check_c(filled, it["item_id"])
        errs_var = check_c(filled_var, it["item_id"])
    elif lang == "Java":
        errs = check_java(filled, it["item_id"])
        errs_var = check_java(filled_var, it["item_id"])
    else:
        errs, errs_var = [], []

    compile_ok = (len(errs) == 0)
    compile_ok_var = (len(errs_var) == 0)
    if not compile_ok:
        fail_count += 1

    per_item.append({
        "item_id": it["item_id"],
        "tested_language": lang,
        "filled_path": fname,
        "filled_variant_path": fname_var,
        "compile_ok": compile_ok,
        "compile_ok_variant": compile_ok_var,
        "runtime_ok": "not_executed (no toolchain)",
        "output_match": "not_executed (no toolchain)",
        "errors": errs,
        "errors_variant": errs_var,
        "expected_output_declared": it["expected_output"],
        "notes": (
            "Static analysis only. WS-MID-004는 함수 모듈 발췌(main 불필요), "
            "WS-MID-010은 JUnit5 테스트 클래스(@Test로 실행). gcc/javac 미설치로 런타임 검증 불가."
            if it["item_id"] in NO_MAIN_OK
            else "Static analysis only: brace/paren balance, required keywords, unfilled-blank scan."
        )
    })

verdict = "fail" if fail_count > 0 else "conditional"  # conditional: 정적 통과만, 런타임 미검증
result = {
    "review_id": "RV-CODE-WS-MID-v1",
    "target_batch": "writtensubj_v1",
    "verdict": verdict,
    "tool_availability": {"gcc": False, "javac": False, "java": False, "python": True, "node": True},
    "fallback_mode": "static-analysis",
    "fallback_reason": "gcc/javac 미설치(Windows + git-bash, WSL gcc 없음) — 컴파일·실행·출력 비교 불가. 구문 정적 점검만 수행.",
    "static_checks_applied": [
        "blanks 치환 후 미해결(___) 잔존 여부",
        "중괄호·괄호 균형",
        "필수 헤더/키워드(stdio.h, class, main) 존재(예외 화이트리스트 WS-MID-004·010)",
        "acceptable_variants 첫 항목 스폿체크"
    ],
    "scripts_used": [r"_workspace/h1/_tmp_codecheck.py"],
    "tmp_dir": TMPDIR,
    "summary": {
        "total": len(items),
        "static_pass": sum(1 for x in per_item if x["compile_ok"]),
        "static_fail": fail_count,
        "variant_static_pass": sum(1 for x in per_item if x["compile_ok_variant"])
    },
    "human_action_required": [
        "gcc/javac 설치(MinGW-w64 또는 JDK17) 후 실제 컴파일·실행 재검증",
        "WS-MID-003·004: scanf stdin 필요 → 실행 검증 시 입력 시나리오(예: '0', '-1 5') 준비",
        "WS-MID-010: JUnit5 의존성 필요 → JUnit Console Launcher 또는 Gradle/Maven으로 PASS 확인",
        "expected_output(WS-MID-005의 51000/슈퍼 마리오 등) 실제 stdout과 바이트 단위 비교 권장"
    ],
    "per_item": per_item
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("WROTE:", OUT)
print("verdict:", verdict, "static_pass:", result["summary"]["static_pass"], "/", result["summary"]["total"])
for x in per_item:
    print(x["item_id"], "compile_ok=", x["compile_ok"], "errs=", x["errors"])
