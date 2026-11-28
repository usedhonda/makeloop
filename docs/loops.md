# makeloop に必要なループと、次の作業へ進む条件

調査日: **2026-11-28（日本時間）**。実装に先立つ設計判断の記録。

対象は GitHub で確認した `main@ca7fe2ad63441215b282de049e0a87b5266f52f9`。
比較した先行修正は `fix/preserve-continuation-intent@6fc9a2bc1cec24654160d895708cb133f3788a0b`。
公開一次資料と固定したソースを読み、現行の生成手順・テンプレート・検証器と照合した。
以下では資料で確認した機能と、makeloop に対する設計上の推論を分ける。

## 結論

**makeloop は実行エンジンを増やさず、実際に依存関係や条件分岐がある仕事にだけ、
次へ進む条件を保存契約へ具体化するのがよい。** Codex と Claude Code はすでに、
観察して行動し、結果を確かめ、必要なら続ける実行機構を持つ。今回の不足は反復そのものではなく、
「前段が完了扱いになっているから後段を開始してよい」という判断の根拠を明確にする点にある。

例えば API の変更後、旧版に対する検証記録が `done` のまま残っていても、その記録で新しい
利用側の作業を解禁できるとは限らない。一方、認証方式を二つから選ぶ仕事で片方を採用した後に、
採用しなかった方式の完了まで待つ必要もない。この違いを、今ある未完了項目と証拠の記録で表す。

採用する改善は、必要時だけの **Dependency gates（依存条件の確認）** である。
前提となる成果物・対象・証拠、全て必要な前提と条件付き代替経路、合格・不合格・判断不能の
次の行為を明示する。通常の単純な修正や watcher にグラフ表を強制しない。新しい scheduler、
DB、graph parser、自動 retry、固定の試行上限は追加しない。

この変更はプロンプトによる判断支援であり、排他制御や正しい分岐の機械的保証ではない。
強制力が必要な運用には別途 runtime と検査の設計が必要だが、その必要性は今回のリポジトリと
依頼からは確認できなかった。

## 目次

- [1. 現行 makeloop と調査の境界](#1-現行-makeloop-と調査の境界)
- [2. 混同しやすい四つの仕組み](#2-混同しやすい四つの仕組み)
- [3. Codex と Claude Code のネイティブループ](#3-codex-と-claude-code-のネイティブループ)
- [4. DAG が得意なこと、状態グラフが得意なこと](#4-dag-が得意なこと状態グラフが得意なこと)
- [5. 判定・復旧・終了をどう設計するか](#5-判定復旧終了をどう設計するか)
- [6. 次の実行を誰が起動するか](#6-次の実行を誰が起動するか)
- [7. 三案の比較と具体的な使い分け](#7-三案の比較と具体的な使い分け)
- [8. 今回実装する最小の改善](#8-今回実装する最小の改善)
- [9. 検証計画と主張できる範囲](#9-検証計画と主張できる範囲)
- [10. 一次資料と日付](#10-一次資料と日付)

## 1. 現行 makeloop と調査の境界

makeloop は Claude Code の command と Codex の skill から共有 generator を読み、実行用の
Markdown と状態参照、短い起動文を作るプラグインである。生成した場で仕事を実行するものではない。
現行の [共有手順][M1]、[テンプレート][M2]、[feedback design][M3] には既に次がある。

- 元の目的と受入条件に戻って未完了作業を見つける。
- 証拠の対象・入力・有効性を確かめ、無関係な成功証拠を再利用する。
- 中断した試行を消費済みのまま保持し、結果不明の副作用を再送前に照合する。
- 既存状態、実際の予算、実行主体、host 固有の停止・再開を引き継ぐ。
- 調整や状況整理だけを繰り返す作業を抑え、成果物へ戻る。

したがって、一般的な「失敗時は再試行」「台帳を読んで再開」「一人で管理」といった説明の追加は
既存機能と重なる。狭い不足は、CLOSED CORE の PLAN が依存と影響で次の一手を選ぶよう求める一方、
**依存の成立条件、分岐後の合流、修正で影響を受けた前提の再確認を具体化する規則が薄い**ことである。[M1] [M2] [M3]

これは本番障害の発生件数を測った結果ではない。実ファイルを読んで確認した契約上の不足と、後述する
一次資料の失敗経路から導く改善案である。ユーザーの運用ログ、課金記録、秘密情報は調査対象にしていない。

### 先行ブランチをどう扱うか

指定ブランチの分岐点は `7e05728c1f67780e849fd36032bde93048a06506`。
その先の `6fc9a2b` は `references/output-guide.md` の8行差分で、説明を
「説明（コピー不要）」と明示し、保存 Markdown を参照する短い起動文に分ける変更である。[M4]

現在の main には分岐点以後の検証器や状態保持の改善がある。先行ブランチのファイル全体を
置き換えて取り込むとそれらを戻してしまうため、今回は当該8行の意図だけを現行の構造へ移す。
main の output guide は既に共通の表示規則へ委譲され、短い launch の規則も入っている。
そのため、表示の正本である SKILL.md に説明ラベルを反映し、古い一覧は復活させない。

## 2. 混同しやすい四つの仕組み

「ループ」という名前だけで設計すると、次の四つを一つの仕組みとして扱ってしまいやすい。
ここでは役割で分ける。これは比較のための整理であり、製品が必ずこの四層で実装されているという主張ではない。

| 仕組み | 決めること | 代表例 | それだけでは分からないこと |
| --- | --- | --- | --- |
| ターン内のエージェントループ | 次にどの情報を読み、どの道具を使うか | 読む、編集する、検証する、結果を見て直す | ターン終了後も起動するか |
| 目的を継続する仕組み | 今の目的のために次のターンが必要か | Codex Goal、Claude Code `/goal` | 成果物の受入条件が実際に満たされたか |
| 時刻・イベントによる起動 | いつ実行機会を与えるか | `/loop`、既存 CI や scheduler | 今その作業を進めてよいか |
| 作業間の依存・状態遷移 | どの前提でどの処理へ進むか | DAG、条件付き edge、レビュー待ち | 条件そのものが正しいか、外部効果が一度だけか |

内側で何度も修正できることと、停止したプロセスを翌日復元できることは別である。
タスク一覧が完了したことと、利用者の目的が達成されたことも別である。この区別は
Codex／Claude Code の実行説明、Airflow の task 状態、LangGraph の実行・保存機構から確認できる。[S1] [S2] [A2] [G1] [G4]

makeloop の役割は、これらを一つの独自 runtime に置換することではなく、既存ホストが実行する
仕事の目的・証拠・次の判断・停止条件をつなぐことである。

## 3. Codex と Claude Code のネイティブループ

### 3.1 通常実行でも、複数の行動を続けられる

OpenAI のエージェントループ解説では、モデルがツールを要求し、ハーネスが実行結果を返し、
モデルが次の出力を選ぶ反復が説明されている。Claude Code の説明でも、情報収集・行動・検証は
状況に応じて繰り返される。通常の依頼が「一つのコマンドだけで必ず終了」という意味にはならない。[S1] [S2]

**設計上の推論:** 普通の bug fix で「調べる→修正する→試す→必要なら直す」を行うたびに、
新しい DAG や outer loop を導入する理由はない。反対に、現在の実行が終わった後の継続や定期実行を
約束するには、実際のホスト機能と設定を確かめる必要がある。通常実行と Goal は同じ目的を扱えても、
実行の継続条件は同一ではない。

### 3.2 Codex Goals と `update_plan` は責務が違う

Goals の公式 cookbook は、同じスレッドでターンをまたぐ継続に使う目的、検証方法、制約、範囲、反復方針を
説明する。比較用に固定した Codex `rust-v0.172.0` の `continue_if_idle` は、保存された Goal の状態と
利用可能な機能などを確かめ、ホストの idle 時起動へ継続を渡している。非再試行エラーやホスト側の
retry が尽きたエラーには Goal を止める経路もある。[S3] [S4]

この実装の存在は、特定の ChatGPT／CLI／IDE セッションで同じ操作が公開されている証拠ではない。
生成時は対象ホストで使える開始・停止・再開の面を確認し、使えない機能の起動文を作らない。
目的文を保存しただけで Goal が設定済みになったとも扱わない。

同じ固定版の `update_plan` は step と status を受け取って計画更新イベントを送る。
この経路を見ただけで、依存を強制する DAG scheduler と呼ぶことはできない。
ここで調べたのは `update_plan` の責務であり、Codex 全体に他の orchestration 機能がないという結論ではない。[S5]

**注意:** 解説資料の過去の挙動を現在の保証にしない。例えば cookbook の継続抑制の説明に対し、
固定した公開テストは複数回の空の自動継続と途中の活動を区別している。
その機械的な活動検出も、ユーザー目的への意味のある進捗を証明するものではない。[S6]
どちらの回数も makeloop の新しい既定上限には転記しない。

### 3.3 Claude Code `/goal` の別モデル評価も、検証実行そのものではない

現行公式資料では、`/goal` はターンの後に別のモデルが条件を判定し、必要なら継続する。
評価に使うのは会話へ出た内容であり、評価モデル自身がファイルを読み直したり検証コマンドを
実行したりするわけではない。達成以外にも達成不能の判断や修正を要するエラーで終了し得る。
権限モードも Goal によって拡張されない。[S7]

**設計上の推論:** 「別モデルが完了と判定した」を受入証拠の代わりにしない。
主エージェントが対象、検証、結果、残件を示す必要がある。makeloop の保存契約と会話への結果提示を
結びつける既存の設計は合理的で、グラフ runtime へ置換してもこの問題は消えない。
Claude の非成功終了を Codex の Goal 完了へそのまま移植しないことも必要である。[M2]

### 3.4 task の依存状態と品質 gate

Claude Code の agent teams は共有 task list と依存を持つ。ただし blocked task を teammate が
自分で取得しないという仕組みと、lead／user が割り当てられることは両立する。
公式資料は experimental とし、in-process teammate の再開や task 状態の更新遅れも制限として挙げる。[S8]

`TaskCompleted` hook は検査に応じて task の完了を拒否できる。しかし、その強制力が及ぶのは
設定された検査と対象 event の範囲である。意味のあるチェックを実装せずに hook の存在だけで品質が
保証されるわけではない。[S9]

**makeloop への適用:** 既存 native task ID と成果物・証拠を対応付ければよい。
別の task registry を作って二重に状態更新する必要はない。`completed` というラベルが古い、
または更新されていない場合には実際の証拠を照合し、必要な状態だけ整える。

## 4. DAG が得意なこと、状態グラフが得意なこと

### 4.1 DAG: 必要な結果が揃った作業を進める

DAG は、先行する作業から後続する作業への依存を、循環のない関係として表す考え方である。
Airflow は task の実行順・条件を Dag に持ち、scheduler が依存の成立を見て実行へ渡す。
task 内部の検査の妥当性は task 側の責務として残る。[A1] [A3]

例えば「データ仕様の確定後に API と画面を別々に実装し、双方の結果で統合検証する」なら、
合流に必要な前提を明示すると分かりやすい。だが、全ての行動を task 化すると、独立性のない小さな
編集にも台帳更新と依存管理が必要になる。単一ホストの作業には、それが余計な負担になる場合がある。

条件分岐の後は、全ての上流を無条件に待つと誤る。Airflow の公式例でも、選択されなかった branch の
skip と合流の trigger rule の組合せによって、進むべき join まで skip される例が示されている。[A1]
makeloop に trigger rule の DSL を移す必要はないが、**全て必要な前提と、観測で選ぶ代替経路を
区別する**という設計上の教訓はそのまま使える。

### 4.2 状態グラフ: 観測に応じて前の作業へ戻る

LangGraph は共有 state、処理 node、次の処理を選ぶ edge を持ち、分岐や循環を表現する。
条件付き経路と固定経路を同じ node に重ねると、両方の経路が動く場合があることも公式に注意されている。
実行が終了することや設定された super-step 上限に達することと、成果物の正しさは別の問題である。[G1]

次の図は、この報告で扱う設計上の区別である。図そのものを新しい runtime として実装する提案ではない。

```mermaid
flowchart TD
    P["現在の前提と証拠を読む"] --> G{"次へ進む条件"}
    G -->|成立| A["許可された実作業"]
    G -->|不成立| R["前提の修復"]
    G -->|判断不能| O["不足する観測を得る"]
    A --> V{"結果と残件"}
    V -->|未完了| P
    V -->|全受入条件を確認| D["完了とホスト停止"]
    R --> P
    O --> P
```

実装→検証→修正という循環は、有効な新しい証拠を次の判断へ渡せる。
それに対し「A の担当は B の完了待ち、B の担当は A の完了待ち」は、同じ事実を読み続けても
進まない依存の行き詰まりである。後者には前提の誤りや不足する証拠を調べる具体的な行為が必要になる。
loop を足すこと自体は解決にならない。

### 4.3 workflow と agent は併用できる

LangGraph の公式整理では、workflow は定めた経路を取り、agent は情報に応じて処理と道具を選ぶ。[G5]
実務では外側に明示した依存を置き、各作業の内側を agent に任せることもできる。
ただし、外側が追加する責務を説明できることが条件となる。内側の agent と同じ失敗を別々の retry 方針で
繰り返すだけなら、層を増やすほど試行数と重複操作の判断が難しくなる。

## 5. 判定・復旧・終了をどう設計するか

### 5.1 次へ進む判定は三つに分ける

以下は今回の契約設計で採用する整理であり、全フレームワーク共通の enum ではない。

| 判定 | 具体例 | 次の行為 |
| --- | --- | --- |
| 合格／成立 | 現在の API 仕様と対象に合う契約検証がある | 成立した依存を使う次の実作業へ進む |
| 不合格／不成立 | 現在の仕様への適合検証が失敗している | 許可された前提修復や別仮説へ進む |
| 判断不能 | 記録は旧版だけ、取得が失敗、外部操作の応答がない | 最小限の観測・結果照合を行う。推測で合格にも失敗にも寄せない |

ここでいう gate は、新しいユーザー承認を一律に要求するものではない。
なお、分岐条件として正常に観測した false は観測失敗ではなく、正規の代替経路を選ぶ値になり得る。
既に許可されている修復は実行できる。権限や必須レビューの境界は元の契約に従う。
判断不能を勝手に「false なので代替経路へ」と解釈すると、例えば外部処理が成功したか不明なまま
二度目の投入をしてしまう。逆に、観測できる情報があるのにユーザー確認だけを待つのも不要である。

### 5.2 修正で影響を受けた証拠だけ確認し直す

前段の変更があれば、後段で使う証拠が今も有効かを判定する。対象 SHA だけを厳密一致させれば
十分とも、SHA が違えば全て無効とも限らない。検査対象・入力・環境・関連する変更・元の検証規則を
合わせて考え、失効した証拠だけを更新する。必須 gate が exact revision を要求するならそれに従う。

具体例として、API schema を直した後は旧 schema の適合結果を現行の証拠にできない。
一方、API に関係しない表示文言の証拠まで一律に捨てる必要はない。
これは既存の evidence map の有効性規則を依存先の判断に適用するもので、全 task の初期化や
毎回の full suite を追加する提案ではない。[M2] [M3]

### 5.3 checkpoint は外部副作用の成功記録と同一ではない

LangGraph の資料は、retry／resume で処理が再実行され得ること、外部処理の成功後に acknowledgement を
失うとローカル状態だけでは結果が分からないことを説明する。安定した idempotency key があっても、
相手がその key を扱うことが前提である。結果不明なら外部状態を照会する必要がある。[G2]

例えば PR 作成要求が GitHub には届き、応答の前にホストが停止したとする。
状態ファイルに PR URL がないだけでは、PR がないとは言えない。再開では branch や既存 PR を照合し、
成功済みならその PR を使って次へ進む。この取り扱いは現行 makeloop に既にあるため、
今回別の retry layer として再実装しない。[M2] [M3]

LangGraph の interrupt も、同じ thread の状態から明示的に再開し、node の先頭から処理が走り直す。
永続化の前提は checkpointer と durability 設定にも依存する。[G3] [G4]
保存 Markdown の存在だけで runtime と同等の耐障害性を主張することも、runtime 導入だけで
外部効果の exactly-once を主張することもできない。

### 5.4 完了、未完了停止、待機は違う

| 状況 | 成果物の扱い | 継続・停止の扱い |
| --- | --- | --- |
| 元の全受入条件と必要な納品が成立 | 完了 | 選択したホストの実際の停止処理を行う |
| 次の有用な許可済み作業がある | 未完了 | 同じ目的・既存状態で続ける |
| 必須の外部レビューだけが残る | レビュー未達のまま | 相手と再開条件を記録し、ホストに応じた非成功終了／待機 |
| 実際のユーザー予算・platform 制限・取消 | 未完了なら未完了 | 新しい仕事を止め、結果照合と checkpoint を残す |
| task list や graph が終了しただけ | 受入証拠をまだ確認する | runtime の終了を目的達成と同一視しない |

上限は、その値と出所、何を止めるかが必要である。フレームワークの既定値を読んだからといって
makeloop の作業上限を新設しない。内部の停滞確認をユーザーが設定した予算と同じ扱いにもしない。
単に同じ状態を整理し直すだけのループにはせず、有用な修復・観測が尽きた時は具体的な再開条件を残す。

## 6. 次の実行を誰が起動するか

同じ状態を継続更新する仕事では、次の実行を起動する責任と、状態を書き込む責任を確認する。
一人の実行主体が複数の worker へ作業を渡すことと、独立した Goal・cron・Stop hook が同じ状態を
別々に進めようとすることは違う。複数プロセスを一律に禁止する趣旨ではない。
Airflow の複数 scheduler は DB lock などの協調機構を持つため、その方式を単純な重複起動と同一視しない。[A3]

**makeloop での判断:** 既存の run／session／job と owner を照合し、その仕組みに戻す。
graph の node を増やしたことや task の状態を更新したことを、外側の起動設定と取り違えない。
実行中の Goal があるのに、同じ保存状態へ別の `/loop` を追加する起動文を出さない。
生成処理は起動・scheduler 作成・owner の交換を実行しない。

### ホスト差異は固定値で消さない

Claude Code の現行 scheduling docs は、固定間隔を cron に変換し、実行中セッションのターン間で
起動すると説明する。遅れた回数を全て追いつく保証ではない。固定 task と self-paced wakeup は再開時の
扱いも異なる。[S10]

期限にも差がある。調査日の `Recurring task expiry` 節は新しい recurring task の30日と、
v2.1.330 より前の `CronCreate` で作った task が保持する7日を区別している。[S10]
現行 makeloop の「session loop は7日」という無条件の記述は、これを表せない。[M5]

今回の修正は「30日」と一律に置換せず、対象ホスト／既存 task の確認できた期限を保存するようにする。
既存 job を更新・再作成して期限を延ばす処理は加えない。`run-indefinitely` は利用者の意図であり、
稼働や永続化の保証ではない。古い job と新しい host を混同しないことが重要になる。

## 7. 三案の比較と具体的な使い分け

以下は仕様と失敗経路に基づく設計比較である。成功率、実行時間、費用の A/B 実測ではない。
「軽量なら必ず速い」「graph なら必ず安全」といった数値や保証は置かない。

| 選択肢 | 適する仕事 | 得られるもの | 主な失敗モード・負担 | 今回の判断 |
| --- | --- | --- | --- | --- |
| 変更なし | 単一成果物、単純な修正、普通の watcher | 既存の実行方式と小さい契約 | 複数の依存・分岐があると完了ラベルの解釈に頼りやすい | 単純な仕事には維持 |
| 軽量な prompt／contract guidance | API→利用側→検証、条件分岐、既存 PR の修正、途中再開 | 次の行為と証拠の対応が明確。既存ホストと状態を使える | モデルの指示遵守に依存。排他・永続実行を機械的には保証しない | **今回採用** |
| full graph runtime | 多数の長期 job、複数 worker の合流、プロセス障害後の自動再開が必須 | 明示的な遷移、保存、retry 境界、運用上の観測面 | adapter、状態移行、権限、取消、再送、二重 scheduler の管理が必要 | 今回は導入しない |

### ユーザーケースで判断する

| 依頼・観測 | 適した扱い | 避けたい失敗 |
| --- | --- | --- |
| 一つの関数の不具合を直して既存テストで確認 | 普通の goal／通常実行。追加の依存節は省く | 一つの編集を何段階もの graph に分割 |
| API schema と画面を更新し、動作を一緒に確認 | schema の現行証拠と画面の証拠が必要な合流を記す | 片方の green だけで完成 |
| 環境によって native／互換経路を選ぶ | 観測した条件と選択経路を記す。未知なら観測 | 未選択経路を待ち続ける、未知を false に変換 |
| 変更後も古い review が承認済み | その review の適用範囲・失効規則を確認する | 古い `approved` の文字だけで後続へ進む |
| 作成要求の応答が失われた既存 PR | 既存 PR を照合して同じ成果物で続ける | URL が状態にないという理由で再作成 |
| 外部レビューのみ待機 | 現在の証拠、担当、再開条件と選択済み host 制御を残す | レビューを催促する新しい監視係を際限なく増やす |
| A と B が相互に待機 | 誤った依存／不足する観測を診断し、許可済みの一手へ | 調整用 task を追加して相互待ちを温存 |
| 多数の長期処理を障害後も自動復旧したい | 必要な保証を定義して runtime を別途評価する | Markdown だけで運用品質を約束 |

full runtime を再検討する境界は、仕事の大きさという印象ではない。
例えば「複数 worker の処理を durable に合流し、落ちた host に依存せず再開する」など、既存ホストと
契約では満たせない具体的な要件がある場合である。その時は状態 schema の互換性、冪等性、重複投入、
取消、誰が起動するかを含む別の設計と検証が必要になる。[G2] [G3] [G4]

## 8. 今回実装する最小の改善

### 8.1 条件付きの生成規則

共有 generator から既存 feedback guide とテンプレートへ次をつなぐ。
本節の基本方針は実装前に定めた。実生成例で見つかった過剰な直列化については、
対象の特定を補足した。実際の確認結果と修正経緯は [検証記録](checks.md) に分けて残す。

1. **追加条件:** closed の仕事に実際の依存・条件分岐・合流がある場合だけ。
   通常の「編集して検証」という流れだけを理由に全作業へ追加しない。
2. **対象の特定:** 次の行為、その前提、対象・入力・環境と証拠参照を具体化する。
   native task がある場合は同じ ID と成果物を参照し、並行する台帳を作らない。
   現行仕様が分かれば進められる独立した client 作業に、API 実装の検査成功まで要求しない。
   必須の証拠を揃えるのは、その証拠を実際に必要とする統合の時点である。
3. **条件の区別:** 全て必要な前提と、条件で選ぶ代替経路を区別する。
   未選択経路は成立した選択根拠を残す。元の必須受入条件を任意化する抜け道にはしない。
4. **次の判断:** 成立なら実作業、不成立なら許可された修復、判断不能なら最小の観測。
   生きている外部処理や本当の承認待ちは元の owner／host の待機・再開規則に従う。
5. **修正と再開:** 影響する前提の証拠だけ確認し直す。既存の状態・履歴・予算は保持し、
   結果不明の副作用は再送せず照合する。
6. **相互待ち:** 成立していない前提の循環を診断する。元の要件や権限を消して解消したことにせず、
   有用な修復・観測・独立作業か、具体的な外部待ちへ進む。調整専用の loop は作らない。

新しい永続フィールドを必須化しない。契約生成時に既存 state の bytes を書き換えず、
実行時の必要な判断を、既存の未完了項目・証拠・次の行為へ記録する。
過去の契約を refine する場合は、今回要求された範囲だけ変える。保存場所の migration は行わない。

### 8.2 表示と host 境界

詳細は `.loop/api.md` のような短い名前の保存 Markdown に残す。
会話の「説明（コピー不要）」は、実行する内容と完了条件を1〜2文で説明する。
起動文は既存のホスト別テンプレートを使い、保存ファイルへの参照を中心にする。
依存の一覧や復旧手順を launch に展開しない。[M4]

ここには実在しない契約を起動する貼り付け用コマンドを置かない。対象 host と保存ファイルが確認できた
実際の生成時にだけ、その選択に合う短い launch を出す。

Claude の期限記述は前節の調査に基づき、確認した job／host の値に結びつける。
Codex／Claude の Goal、通常実行、open watcher の起動形式や成功／非成功の区別は変更しない。
同じ目的への第二の scheduler を導入せず、ホスト自身の retry を別の契約上の retry で増やさない。

### 8.3 調査と実装の対応

| 確認した根拠 | 今回の判断・変更 |
| --- | --- |
| native plan／task status と受入証拠は別 [S5] [S8] [S9] | 前提を現在の証拠へ結びつける |
| 分岐と合流の条件は同一でない [A1] [G1] | 全必須前提と選択経路を分ける |
| state graph の反復でも判断関数は必要 [G1] [G5] | gate ごとの次の実作業・観測を具体化する |
| checkpoint と外部効果は原子的とは限らない [G2] [G3] [G4] | 現行の結果照合を保持し、新規 retry を設けない |
| native continuation が既にある [S3] [S4] [S7] [S10] | 既存 owner を維持し、runtime を追加しない |
| job 作成時期で expiry が異なる [S10] | 7日固定を、確認できた job／host の期限へ |
| 先行修正のコピー形式 [M4] | 現行の表示規則に説明ラベルを移し、既存の短い launch を保持 |

## 9. 検証計画と主張できる範囲

実装後は、既存の出力・launch・状態保持を守る代表的な決定論的チェックと、少数の生成／判断例を使う。
graph runtime の性能測定や、本物の Goal／schedule の起動は行わない。

| 代表ケース | 確認する違い |
| --- | --- |
| 前段は done、証拠は関連変更前 | 影響する証拠を確認し直し、無関係な成功は残す |
| 合格した選択経路と未選択の代替 | 代替を AND 待ちにしない。unknown は別に扱う |
| 真に全て必要な合流の片方が未達 | 必須前提を選択肢に変えて通過しない |
| 相互待ち／外部待ち | 有用な診断と本当の待機を区別し、調整 loop を生まない |
| 既存 Goal と累積状態からの継続 | owner・履歴・実際の制限を保持し、二重起動しない |
| 単純な closed と open watcher | 追加の依存節を省き、元の起動形式・state／cursor を保つ |

指示語の存在を regex で調べるだけの「意味的 validator」は追加しない。
生成された契約と実際の次の判断を読み、誤った代替行為が出ていないかも確認する。
決定論的な出力検査は保存パスや copy block の整合性を確かめるもので、モデルが常に正しい依存判断を
行う証明ではない。[M6]

この調査で主張できないものも明確にする。

- 実ホストでの長時間実行、GUI への貼り付け、停止・再開を実測した保証。
- モデル横断の成功率改善、費用削減率、実行時間の効果量。
- Markdown による mutex、exactly-once、厳密な deadline、完全な deadlock 検出。
- 読んだ公開版と、全ユーザーの host が同じ機能を公開しているという保証。

新しい規則が仕事を増やすだけなら採用価値はない。必要な場合だけ短く具体化でき、単純な仕事を
変えないことも同じ受入条件として検証する。実施した確認、観測した不適合と修正、未検証の範囲は
[checks.md](checks.md) と PR に記録する。

## 10. 一次資料と日付

全て **2026-11-28 に確認**。公開日・版の確認日を混同しない。日付のない live docs は将来変わる。
検索スニペットだけで採用せず本文を確認し、固定できるものには commit URL を併記した。
Airflow は `stable` の本文が **3.4.0** と表示したものを読んだ。固定版 URL での再取得は確認できていない。

| ID | 資料・該当部分 | 公開日・固定点／限界 |
| --- | --- | --- |
| S1 | [OpenAI: Unrolling the Codex agent loop][S1] — The agent loop | 公開 2026-01-23。内側の構造の説明。現行全製品の機能一覧ではない |
| S2 | [How Claude Code works][S2] — The agentic loop | 更新日表示なし。公開説明の確認 |
| S3 | [Using Goals in Codex][S3] | 公開 2026-05-09。契約設計の説明に使用。細部は固定ソースと照合 |
| S4 | [Codex Goal runtime][S4] と [error handling][S4e] | `rust-v0.172.0`、`3d86e43b…`。公開 release は 2026-11-24。ホスト側開始判断とエラー停止の範囲を確認 |
| S5 | [Codex plan arguments][S5] と [handler][S5h] | 同 commit。`update_plan` の責務に限定した読取 |
| S6 | [Codex empty continuation tests][S6] と [continuation prompt][S6p] | 同 commit。公開コードを読んだもので、テストをこの環境で実行した結果ではない |
| S7 | [Claude Code goal][S7] — evaluation、resume、turn failure | 更新日表示なし。別モデル評価と実際の検証を区別 |
| S8 | [Claude agent teams][S8] — Assign and claim tasks、Limitations | 更新日表示なし。experimental と復元・状態更新制限を含む |
| S9 | [Claude hooks][S9] — TaskCompleted、Stop | 更新日表示なし。今回 hook は追加・実行しない |
| S10 | [Claude scheduled tasks][S10] — expiry、limitations、実行時機 | 更新日表示なし。新旧ジョブと self-paced／fixed の差を保持 |
| G1 | [LangGraph Graph API][G1]、[固定本文][G1p] | docs commit `ab83b7ef…`、2026-11-06。版に依存する recursion 既定値は実装へ転記しない |
| G2 | [LangGraph Fault tolerance][G2]、[固定本文][G2p] | 同 commit、2026-11-06。retry 境界、idempotency、acknowledgement 不明 |
| G3 | [LangGraph Interrupts][G3]、[固定本文][G3p] | docs commit `e8236f8d…`、2026-11-23。resume は同じ thread、node を再実行 |
| G4 | [LangGraph Checkpointers][G4]、[固定本文][G4p] | `ab83b7ef…`、2026-11-06。保存設定と障害時の残存状態 |
| G5 | [LangGraph Workflows and agents][G5] | 公開更新日未確認。workflow と agent の区別 |
| A1 | [Airflow Dags][A1] — branching、trigger rules | 本文表示 3.4.0、公開更新日未確認 |
| A2 | [Airflow Tasks][A2] — relationships、task instances | 同上。実行状態と受入証拠の区別に使用 |
| A3 | [Airflow Scheduler][A3] — scheduling、multiple schedulers | 同上。依存の実行責任と DB による協調 |

### リポジトリの固定参照

- [M1: 共有生成手順][M1] — Step 3、Step 5、Step 6。
- [M2: canonical template][M2] — CLOSED CORE、STATE、PLAN、DECIDE、OPTIONAL。
- [M3: feedback design][M3] — evidence、recovery、state、watcher。
- [M4: 指定先行修正][M4] — output-guide の説明と貼り付け部分。
- [M5: Claude host guide][M5] — session loop の期限に関する従来記述。
- [M6: validation README][M6] — 構造検査の範囲と、生成／判断の独立確認。

[S1]: https://openai.com/index/unrolling-the-codex-agent-loop/
[S2]: https://code.claude.com/docs/en/how-claude-code-works#the-agentic-loop
[S3]: https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex
[S4]: https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/goal/src/runtime.rs
[S4e]: https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/goal/src/extension.rs
[S5]: https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/protocol/src/plan_tool.rs
[S5h]: https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/plan.rs
[S6]: https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/thread_goal_empty_responses.rs
[S6p]: https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/goal/templates/goals/continuation.md
[S7]: https://code.claude.com/docs/en/goal
[S8]: https://code.claude.com/docs/en/agent-teams
[S9]: https://code.claude.com/docs/en/hooks#taskcompleted
[S10]: https://code.claude.com/docs/en/scheduled-tasks
[G1]: https://docs.langchain.com/oss/python/langgraph/graph-api
[G1p]: https://github.com/langchain-ai/docs/blob/ab83b7efb0fce580cbca80ea27c5a5d409c108d2/src/oss/langgraph/graph-api.mdx
[G2]: https://docs.langchain.com/oss/python/langgraph/fault-tolerance
[G2p]: https://github.com/langchain-ai/docs/blob/ab83b7efb0fce580cbca80ea27c5a5d409c108d2/src/oss/langgraph/fault-tolerance.mdx
[G3]: https://docs.langchain.com/oss/python/langgraph/interrupts
[G3p]: https://github.com/langchain-ai/docs/blob/e8236f8db800fa185377a5b77a8aa20520e6cf5b/src/oss/langgraph/interrupts.mdx
[G4]: https://docs.langchain.com/oss/python/langgraph/checkpointers
[G4p]: https://github.com/langchain-ai/docs/blob/ab83b7efb0fce580cbca80ea27c5a5d409c108d2/src/oss/langgraph/checkpointers.mdx
[G5]: https://docs.langchain.com/oss/python/langgraph/workflows-agents
[A1]: https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html
[A2]: https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/tasks.html
[A3]: https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/scheduler.html
[M1]: https://github.com/usedhonda/makeloop/blob/ca7fe2ad63441215b282de049e0a87b5266f52f9/plugins/makeloop/commands/makeloop.md
[M2]: https://github.com/usedhonda/makeloop/blob/ca7fe2ad63441215b282de049e0a87b5266f52f9/plugins/makeloop/templates/loop-prompt.tmpl.md
[M3]: https://github.com/usedhonda/makeloop/blob/ca7fe2ad63441215b282de049e0a87b5266f52f9/plugins/makeloop/references/feedback-design.md
[M4]: https://github.com/usedhonda/makeloop/commit/6fc9a2bc1cec24654160d895708cb133f3788a0b
[M5]: https://github.com/usedhonda/makeloop/blob/ca7fe2ad63441215b282de049e0a87b5266f52f9/plugins/makeloop/references/claude-code.md
[M6]: https://github.com/usedhonda/makeloop/blob/ca7fe2ad63441215b282de049e0a87b5266f52f9/plugins/makeloop/validation/README.md
