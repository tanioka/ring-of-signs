import sys, subprocess, re, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))          # 処理系はこのファイルと同じ場所(リポジトリの根)
import sign_interp as S
S.DEF_END_BLANK[0] = True          # CLI と同じく、定義の終わりの空行を見る(試験の源も空行を置く)
CHECKINT = os.environ.get("DT_CHECKINT") == "1"          # 既定のモードのインタープリタを --check-int で走らせる(コンパイラと比べる時の約束)
_ARITH, _FAST = S.arith, S.FAST[0]
def interp(src, strict):
    S.STRICT_GATES = strict
    ci = CHECKINT and not strict
    S.INTCHK[0] = ci; S.arith = S.arith_checked if ci else _ARITH
    S.MEMORY.clear()                                           # 試験ごとに記憶を空にする(前の試験の書き込みを持ち越さない。コンパイラは毎回まっさらな機械)
    try:
        S.DVS[0] = False
        S.PARSE_FILE = os.path.abspath("t.sn"); S.CURFILE[0] = S.PARSE_FILE      # CLI と同じく、ファイルの置き場で layer が決まる(R62)
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            if strict:
                n_ = len(S.IMPORT_STACK); S.IMPORT_STACK.append(S.PARSE_FILE)
                try: r = S.run(src)
                finally: del S.IMPORT_STACK[n_:]
            else:
                n_ = len(S.IMPORT_STACK)
                try: r = S.run_default(src, "t.sn")[0]      # 既定のモードは CLI と同じ道(run_default)
                finally: del S.IMPORT_STACK[n_:]
        S.DVS[0] = False
        v = r[-1] if r else None
        if S.is_unit(v): return "!_"
        return S.show(v)
    except BaseException as e: return "ERR " + str(e)[:50].replace("\n", " ")
def asm(src, strict):
    open('t.sn', 'w').write(src)
    cmd = ['python3', 'sign_interp.py', '--asm'] + (['--strict'] if strict else [])

    r = subprocess.run(cmd + ['t.sn'], capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not r.stdout.strip(): return "ASMERR " + (r.stderr or r.stdout)[:60].replace("\n", " ")
    open('t.s', 'w').write(r.stdout)
    e = subprocess.run(['python3', 'a64emu.py', 't.s', '/dev/null', '30000000'], capture_output=True, text=True, timeout=600)
    m = re.search(r"end=(\S+) x0=(-?\d+) x2=(\d+)", e.stdout)
    if not m: return "EMU " + (e.stdout + e.stderr)[-60:].replace("\n", " ")
    if m.group(1) != "ret": return "END " + m.group(1)
    x = int(m.group(2))
    if x == -(1 << 63) and int(m.group(3)) == 0x55: return str(1 << 63)     # 根の答えが `!_` になりえない UInt の 2^63(コンパイラが x2 に印を置く)
    return "!_" if x == -(1 << 63) else str(x)
mode = sys.argv[2] if len(sys.argv) > 2 else "all"
def main_():                                                  # CLI と同じ大きいスタックで(入れ子の深さの上限を CLI と揃える。V10)
    for line in open(sys.argv[1], encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or '§' not in line: continue
        k, src = line.split('§', 1)
        src = src.replace('⏎', '\n').replace('⇥', '\t') + '\n'
        si = interp(src, True); di = interp(src, False)
        def listchk(src, iv, strict):
            """答えがリストの時: 最後の行を `(行) ' k` にして、要素ごとに比べる(長さは、1つ先が `!_` かで見る)"""
            iv2 = re.sub(r"\$(<fn/\d+>|[A-Za-z_][\w$]*)", "'F'", iv)      # 関数の番地(`$inc`)は、出す側では印の数(利用者の決め 2026-11-29): 正の数なら通す
            iv2 = re.sub(r"(?<![\w`])!_(?![\w`])", "None", iv2)                 # 要素の `!_`(写像の点なしが器に残す答え): 出す側では niche の要素で、`(行) ' k` が `!_`
            try: vals = eval(iv2)
            except Exception: return None
            if not isinstance(vals, list) or not all(isinstance(v, int) or v == 'F' or v is None for v in vals): return None
            ls = src.rstrip('\n').split('\n'); last = ls[-1]
            for k in range(len(vals) + 1):
                s2 = '\n'.join(ls[:-1] + ['(%s) \' %d' % (last, k)]) + '\n'
                a = asm(s2, strict); want = ("!_" if vals[k] is None else str(vals[k])) if k < len(vals) else "!_"
                if k < len(vals) and vals[k] == 'F' and a.isdigit() and int(a) > 0: continue
                if a != want: return "LIST[%d]=%s want %s" % (k, a, want)
            return iv
        def strchk(src, iv, strict):
            """答えが文字・文字列の時: 文字は文字コード、文字列は `(行) ' k` で 1 文字ずつ文字コードを比べる(出す側は文字・文字列を番地と数で持つ)"""
            ls = src.rstrip('\n').split('\n'); last = ls[-1]
            if len(iv) == 2 and iv[0] == '\\': return iv
            if not (len(iv) >= 2 and iv[0] == '`' and iv[-1] == '`'): return None
            body = iv[1:-1]
            if '`' in body or '\\' in body: return None
            for k in range(len(body)):
                s2 = '\n'.join(ls[:-1] + ['(%s) \' %d' % (last, k)]) + '\n'
                a = asm(s2, strict)
                if a != str(ord(body[k])): return "STR[%d]=%s want %d" % (k, a, ord(body[k]))
            return iv
        def fnok(iv, sa): return re.fullmatch(r"\$(<fn/\d+>|[A-Za-z_][\w$]*)", iv) is not None and sa.isdigit() and int(sa) > 0
        def charok(iv, sa): return len(iv) == 2 and iv[0] == '\\' and sa == str(ord(iv[1]))
        def unitok(src, iv, sa, strict):
            """答えが `!_` で、出す側が 0(器の `__` は長さ 0 の器、x0 = 0): `(行) ' 0` も `!_` なら同じ答え(Int の 0 なら 0 になる)。
            出す側が 0 でない数なら、空の器(要素が全部消えた器。x0 は置き場の番地)かを `(行) ' 0` が `!_` で `||(行)||` が 0 かで見る(Int なら長さは絶対値)"""
            if iv != "!_" or not sa.lstrip("-").isdigit(): return False
            ls = src.rstrip('\n').split('\n')
            if asm('\n'.join(ls[:-1] + ["(%s) ' 0" % ls[-1]]) + '\n', strict) != "!_": return False
            return sa == "0" or asm('\n'.join(ls[:-1] + ["||(%s)||" % ls[-1]]) + '\n', strict) == "0"
        def oneok(src, iv, sa, strict):
            """答えが Int で、出す側が器(長さ 1 になりうる器の番地。根の印字では旗 x2 で Int として出す): `||(行)||` が 1 で `(行) ' 0` が同じ数なら同じ答え(R24 の [x] ≅ x)"""
            if not iv.lstrip("-").isdigit() or not sa.lstrip("-").isdigit() or iv == sa: return False
            ls = src.rstrip('\n').split('\n')
            return asm('\n'.join(ls[:-1] + ["||(%s)||" % ls[-1]]) + '\n', strict) == "1" and asm('\n'.join(ls[:-1] + ["(%s) ' 0" % ls[-1]]) + '\n', strict) == iv
        def addrok(iv, sa): return iv.startswith("0x") and sa.lstrip("-").isdigit() and int(iv, 16) == int(sa)
        def uintok(iv, sa): return iv.isdigit() and sa.lstrip("-").isdigit() and (1 << 63) <= int(iv) < (1 << 64) and int(iv) - (1 << 64) == int(sa)    # UInt の 2^63 以上は、x0 の 64 ビットを符号つきで読むと負
        if mode == "default":
            sa = asm(src, False)
            if di.startswith("[") and not sa.startswith(("ASMERR", "EMU", "END")): sa = listchk(src, di, False) or sa
            if uintok(di, sa): sa = di
            if not sa.startswith(("ASMERR", "EMU", "END")) and (charok(di, sa) or fnok(di, sa) or addrok(di, sa) or unitok(src, di, sa, False) or oneok(src, di, sa, False) or (di.startswith("`") and strchk(src, di, False) == di)): sa = di
            flag = "" if sa == di or (di.startswith("<fn") and sa.startswith("ASMERR")) else "  <<<"
        else:
            sa = asm(src, True) if mode != "noasm" else "-"
            if si.startswith("[") and not sa.startswith(("ASMERR", "EMU", "END", "-")): sa = listchk(src, si, True) or sa
            if uintok(si, sa): sa = si
            if not sa.startswith(("ASMERR", "EMU", "END", "-")) and (charok(si, sa) or fnok(si, sa) or addrok(si, sa) or unitok(src, si, sa, True) or oneok(src, si, sa, True) or (si.startswith("`") and strchk(src, si, True) == si)): sa = si
            flag = "" if sa == si else "  <<<"
        print(f"{k}: strict={si:12} default={di:12} sasm={sa:14}{flag}")
S.run_with_big_stack(main_)
