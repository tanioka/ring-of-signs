# countersign の変更を移した記録(2026-11-30)

countersign(tanioka/countersign)と signet-ring は、countersign の最初のコミット `8e8cf9d`(2026-11-19)から分かれた。
ここでは signet-ring を土台にして、countersign が 11-19 より後に中心のファイル(`sign_interp.py`・`sign_asm.py`・`std.sn` ほか)へ入れた 65 本を1本ずつ見た。

- 決め方: 仕様(johnny-shaman/Sign の `documents/` が最上位、次に `alpha1/docs`)に合う側を採る。両方が同じ設計者の答えを入れていれば、signet-ring の物を残す。仕様が割れている所は signet-ring の読みを残し、`designer_questions.md` に問いを足す。
- 確かめ: 1本ごとに、signet-ring の試験 928 件をインタープリタ(`--strict` と既定)で元の signet-ring と比べ、まとまりごとに `dt.py` の全件(コンパイラとの比べも)を基準と比べた。最後の状態で全件が基準と一致する(基準の無い cases74 は、移す前の出力と一致)。
- countersign だけが変えて signet-ring が変えていないファイル(`sign_types`・`sign_neon`・`sign_inline`・`sign_asmpar`・`sign_check`)は countersign の版にした。`sign_opt` は3方向で合わせた。

## 移さなかった物・後回しの物

- `--asm --strict` の作り: countersign は構文木を書き換えてから既定の読みで出す(`strict_rewrite`・`StrictRefusal`・`--via-sir`)。signet-ring は生成器が `--strict` の値の読みで直接出す。作りが違うので、countersign の strict_rewrite の系統は移していない。
- SIR の道(`sign_sir.py`・SirZ・`formal/` の Lean の証明): 2026-12-01 に、選んだ時だけ通る別の道(`--asm --via-sir`)として入れた。signet-ring の読みと分かれる形は下げない。Lean は評価器の2つ(SirZ・SirZCall)だけ。くわしくは `docs/sir/README.md`。
- A3(Int の溢れは `!_`): 両方が別の作りで入れている。signet-ring の作り(溢れの道を冷たい所へ置く・V11 の知らせ・UInt)を残し、countersign の作り(`mu_hard`・受けられない位置で止める)に乗るコミットは、誤答の直しだけを抜き出した。

## 1本ごとの扱い

| countersign | 中身 | 扱い | わけ |
| --- | --- | --- | --- |
| --- | --- | --- | --- |
| a33b9d6 | --strict で最後でない枝の再帰も深さを数える | 移さない | 仕様が割れている(value_spec V10 本文と同じ節の 279 行・formal Scope/Stack.lean の arm_tail)。signet-ring の読み(腕は末尾)を残す。設計者への質問 |
| 49e7ed8 | R66・R93 の分岐を除く | 移す | signet-ring は R66_ON = False で止めていただけ。動きは同じで、死んだ符号を消す |
| 12cf551 | std.sn の番地を STD_W4・STD_W8 に | 既にある | signet-ring も同じ変更を持つ。リストを渡す所の `~s`(平らに繋ぐ読み)は signet-ring の物を残す |
| 62a141c | ##・### を # と同じに読み、--emit-st で印を保つ | 移す | 読み方は signet-ring と同じ(#302 の 6)。印を保つ分が足される |
| 3e578d9 f1fde70 b793287 063fa74 3b2b83e f65b06e f95fb78 55541e6 eee93dc 0528a50 7ed532d 4f5f12a ffa57c7 8313602 542e94b d8a6b52 026f00a | --asm --strict の strict_rewrite(木を書き換えて既定の読みで出す)と via-sir | 移さない | signet-ring は strict_rewrite を消し、生成器が --strict の値の読みで直接出す(sign_asm の STRICT)。作りが違い、signet-ring の方が新しい |
| 1084bad d738735 e605e4d ae0ab38 c197eb7 | SIR の道の広げ | 後回し | sign_sir.py ほか SIR の部品は signet-ring に無い。別にまとめて決める |
| 2307d5a | R22: 実体の形が深くなり続ける再帰を G7 で断る | 移して直す(nest_shape_gate だけ。積 `,` の形だけを断る) | signet-ring に無かった(仕様 coproduct_spec の例 `f : [x ~xs] ? f [xs , xs]` は G7)。同じ衝突に入っていた branch_unit_gate(G22)は signet-ring が別の所で作り直しているので入れない |
| 13e1cad | R49: `q : $w` の名前を voidnames に | 移して直す | signet-ring の unit_like は zeronames だけを見ていて、`q : $w` の枝を G22 にしなかった。voidnames を足して unit_like から見る |
| 9750da0 | #302 の答え(同じ枚の同名は知らせて `!_`・構造体の欄の自分の名前は外を指す・値の輪は `!_`) | 既にある | signet-ring が同じ答えを入れていて、欄の名前を外へ向ける所(outer_self)は signet-ring の方が広い |
| 82433fe | #302 その 3: 前置 ~ は余積を掴む | 既にある | 同じ答えを signet-ring も入れている(コメントだけの違い) |
| 2082618 | A3: Int の溢れは `!_`(機械語・--check-int) | 移さない | signet-ring が同じ答えを別の作り(溢れの道を冷たい所へ・V11 の知らせ・UInt)で入れている。countersign の作り(mu_hard と、受けられない位置で実行時に止める)を半分だけ混ぜると壊れるので、signet-ring の作りを残す |
| 9799e2b | A5: 既定のモードも同じ枚の同名は `!_` | 既にある | signet-ring は既定のモードも同じ道(--strict の値の段)で走らせるので、同じ答え |
| d8ac3f8 | A5: 取り込みの公開との同名も知らせて `!_` | 既にある | signet-ring も同じ答え(dup_note)。菱形の取り込みを同名に数えない所は signet-ring の方が細かい |
| b9cbd26 | 既定のモードも溢れは `!_`・値域の外の字面・--asm の自動オプション | 移さない | 既定の溢れは countersign 自身が 654ec6b で戻した(利用者の決め: 既定は無制限)。機械語の同名は signet-ring も `!_`。値域の外の字面は既定の無制限と食い違うので既定では断らない |
| 654ec6b | 既定の Int を無制限へ戻す | 既にある | signet-ring の既定も無制限 |
| a141a34 | 仕様の総点検: U+0000 は `!_`(M1)・SIGSEGV の受け皿 | 移す(同名の定義の部分は除く) | 機械語の同名は signet-ring の dedup_defs がある。受け皿は落ちない方針に合う |
| c122685 | 終端の無い規則の ` ' n` を機械語に出す | 移す(strict_rewrite の断りの部分と A3 の mu_hard は除く) | |
| 4e8a391 | 1 つの仮引数に複数の種類(種類ごとに関数を複製) | 移す(StrictRefusal は除く) | |
| c69b749 | 機械: 深さの上限(V10)を再帰する Int の関数の入口で調べる | 移す | linux の時だけ。受け皿は a141a34 と一緒に入る |
| 2a68059 | `!_` の規則を {niche,0,0} で運ぶ・取り出しの添字が壊れる誤答 | 誤答の直しだけ移す | `!_` の規則は A3 の作りに乗る。添字の誤答は signet-ring にもあった |
| c6c2caa | 機械: 文字列どうしの = を条件の位置で出す | 移さない | signet-ring の読みでは、値の口に文字列を渡す countersign の試験の形(`f \`ab\``)がインタープリタでも `!_`(平らに撒かれる)。前提が違うので、確かめられない近道を入れない |
| 536cd4e | 機械: Int だけの積 a , b を並置と同じに | 既にある | signet-ring は prod_scalar・prod_nest で別に扱っている |
| c2d19a0 | R144: `:` の役の断り | 既にある | signet-ring も R144(branch-chain など)を持つ。G7 の `,` の綴りは 2307d5a の直しで入っている |

ほかに、表に無いコミット(`git am` で衝突無く当たり、試験が変わらなかった物)は、そのまま移した: 3957123・3eb22ed・adb8ad1・52f4374・9c1fcdb・00e90d8(G7・G19 の検査)、477033b(底の行が字面だけの再帰の誤答)、c98f231(`--tree`)、c3b431a(R21)、43cede3(枝と兄弟の末尾呼び出し。Int の域だけにした)、2b10cee(R79)、b0329d3(`s * 0` は `!_`)、c9f813b(兄弟への末尾呼び出し。`call_unit` は `unit_result` に戻した)、5c6a8f2(REPL の履歴)、4453dd5(字面の範囲外のスライス)、150831f(公開の印のファイルの取り込み)。
