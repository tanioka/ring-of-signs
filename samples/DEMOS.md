# 新しい見本(2026-11-29)

どれも既定のモードで動かします。`std.sn` と同じフォルダに置いてください。

| ファイル | 何をするか | 動かし方 |
|---|---|---|
| `morse_led.sn` | 文字列をモールス信号にして、GPIO17 の LED で点滅させる | `python3 sign_console.py morse_led.sn --display=null --gpio`(練習は `--gpio=fake`) |
| `primes.sn` | 200 までの素数・個数・いちばん大きい双子素数を出す。インタープリタとコンパイラで同じ出力 | `python3 sign_interp.py primes.sn` / `python3 sign_interp.py --asm --charset=utf32 primes.sn > primes.s` |
| `rot13.sn` | 標準入力の英字を 13 文字ずらして出す(2 回かけると元に戻る)。インタープリタとコンパイラで同じ出力 | `printf 'Hello, Sign!\n' \| python3 sign_interp.py rot13.sn` |
| `wordfreq.sn` | 標準入力の英単語を数え、多い順に 10 個出す。インタープリタとコンパイラで同じ出力 | `printf 'the cat and the hat\n' \| python3 sign_interp.py wordfreq.sn` |
| `sort_viz.sn` | バブルソートを 1 こまずつ棒グラフで見せる。比べている 2 本が赤、終わると緑 | `python3 sign_console.py sort_viz.sn --display=window:4:128x64` |
| `life.sn` | ライフゲーム(32×24 の升目、端はつながる)。キーで種をまき直す | `python3 sign_console.py life.sn --display=window:4:128x96` |

## つなぎ方(morse_led.sn)

GPIO17(11 番ピン)── 330Ω ── LED の長い足、LED の短い足 ── GND(9 番ピン)。`led_gpio.sn` と同じです。

## 確かめたこと

- `morse_led.sn`: `--gpio=fake --timer=virtual` で、ピンの 0/1 の並びが国際規格の長さどおり(点 1・線 3・符号の間 1・文字の間 3・語の間 7 単位)になることを確かめました。`SOS` は `1010100011101110111000101010000000…`。
- `primes.sn`: インタープリタの出力と、`--asm --charset=utf32` で出したコードをエミュレータで走らせた出力が一致。
- `life.sn`: 升目の計算をグライダーで確かめました(4 世代で右下へ 1 升進む)。
- `rot13.sn`: インタープリタの出力と、コンパイルしたコードをエミュレータで走らせた出力が一致(日本語のバイトはそのまま通る)。ファイルの最後の行の値は、どちらも出さない(V9。2026-11-30 から既定のモードも)。
- `wordfreq.sn`: インタープリタの出力と、コンパイルしてエミュレータで走らせた出力が一致。
- `sort_viz.sn`: 32 本を 300 こまで並べ終えることを、絵を書き出して確かめました。

## std.sn の並び(arr_)・メモリの文字列(str_)を置く番地

`arr_` と `str_` は 4 バイト刻みです。置き場の番地は幅 4 の `4x…` で書いてください(`std_demo.sn` の `LINE : 4x00600000` と同じ)。`0x…` は 8 バイトで読み書きするので、インタープリタでは動いても、コンパイルしたコードでは隣の要素と重なります。見本はどれも `4x…` にしました。

## コンパイラの直し

幅つきの番地を返す関数(`slot : k ? WORDS + (STD_W4 * (32 * k))`)の答えの幅が落ちて、8 バイトで読んでいました。返し方がどれも同じ幅の番地なら、その幅で読み書きするように直しました(value_representation.md §5 の、番地が幅を運ぶ読み)。`wordfreq.sn` の単語の照合がこれで正しくなりました。

## sign_console.py の直し

`sign_console.py` は取り込みの行(`` `std.sn`@~ ``)を「定義でない行」として読み飛ばしていたので、`std.sn` の関数が使えませんでした。取り込みを先に読み、自分の定義が勝つように直しました。`std.sn` を取り込むほかの見本(`aht25.sn`・`i2c_scan.sn` など)を `sign_console.py` で動かすときにも効きます。
