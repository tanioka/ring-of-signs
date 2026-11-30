# ring-of-signs

[Sign](https://github.com/johnny-shaman/Sign) の 2 つの実装、countersign と signet-ring を 1 つにまとめたリポジトリ。
2 つは別々に育った系統で、同じ名前のファイル(`sign_interp.py`・`sign_asm.py`・`std.sn` ほか 15 個)の中身が違う。そのため今はそれぞれのフォルダに分けて入れ、食い違いはまだ揃えていない。

| 場所 | 元のリポジトリ | 中身 |
| --- | --- | --- |
| `countersign/` | [tanioka/countersign](https://github.com/tanioka/countersign) | インタープリタ・AArch64 コンパイラ・試験・Lean の証明(`formal/`)・本(`books/`)・実機の確かめ・設計者への質問書 |
| `signet-ring/` | [tanioka/signet-ring](https://github.com/tanioka/signet-ring) | alpha1 を作り直した実装(インタープリタ・コンパイラ・`a64emu.py`・`dt.py`・`tests/`・`samples/`・`docs/`) |

どちらも、元のリポジトリの `main` の履歴をそのまま残して取り込んだ(取り込んだ時点: countersign `cc57fcb`、signet-ring `4f7defa`)。それぞれの使い方は各フォルダの `README.md` を見る。コマンドはそのフォルダの中で走らせる。

```bash
cd countersign && python3 sign_interp.py --version
cd signet-ring && python3 sign_interp.py samples/primes.sn
```

## 仕様

仕様は設計者の [johnny-shaman/Sign](https://github.com/johnny-shaman/Sign) のもの。`documents/` が最上位。実装が仕様と食い違えば実装を直す。

## CI

countersign の CI は `.github/workflows/countersign-*.yml` に移し、`countersign/` の中で走らせる。`countersign/` に変更があったときだけ走る。
