# 依存条件の改善: 実施した確認と限界

確認日: **2026-11-28（日本時間）**。設計根拠と一次資料は [loops.md](loops.md)。
基準は `main@ca7fe2ad63441215b282de049e0a87b5266f52f9`。
研究報告を先にコミットし、その後に生成規則・optional block・代表ケースを変更した。

## 何を確かめたか

今回の変更は保存契約を作る指示である。そのため、既存 checker の回帰検査だけで終えず、
**実際に生成した契約から、観測に応じた次の行動が出るか**も確認した。
以下の PASS は、それぞれ記載した範囲の結果であり、runtime の保証ではない。

生成にはこの ChatGPT Work セッションの agent を使った。セッション上のモデル名は
GPT-6 Astra Pro。maker、actor、reviewer は別のコンテキストで作業したが、モデル系統を
分けた比較試験ではなく、backend snapshot や sampling 設定を固定したベンチマークでもない。
`Codex`／`Claude` というケース名は**合成した出力先 host profile**を意味する。
実製品の session を起動したり、両社のモデルを直接比較したりしていない。

## 1. 既存の決定論的な検査

`plugins/makeloop/validation/` で次を実行した。

```sh
python3 -m unittest test_check_outputs test_launch_output test_handoff_contract test_recovery_contract
```

**75 tests、PASS**。既存の出力構造、launch、引き継ぎ、復旧契約の回帰検査である。
依存関係の意味を全て検証するテストとは扱わない。表示規則を具体化した後には、影響する
`python3 -m unittest test_launch_output` の **37 tests が PASS** した。
この37件は75件の一部であり、112個の異なるテストを通したという意味ではない。

さらに次を確認した。

- `bash .githooks/gate.sh`: PASS。保護対象や gate の弱体化を検査する既存の安全 gate。
- `git diff --check`: PASS。
- canonical template の CLOSED CORE と OPEN CORE を基準 commit と部分文字列で比較:
  **両方とも byte-for-byte 不変**。追加は optional block である。
- JSON fixture の構文と ID の一意性。新規 trace が実在する生成ケースを参照すること。
- checker の Python、保護された eval、`.githooks/`、設定・依存関係は変更していない。

## 2. 生成物の構造と内容

maker には `scenarios.json` から `id`・`request`・`profile` だけを渡し、
checker metadata、期待値、判断 trace は渡していない。現行 command、必要な host/reference、
canonical template と表示規則から、保存ファイル一式と会話を JSON に生成した。
実際の `.loop/` や Goal、schedule、プロジェクトの成果物を操作する試験ではない。

生成後、通常の `check_outputs.py cases.json outputs.json` と、生成していない reviewer による
内容確認を行った。完全な合成出力は [validation の方針](../plugins/makeloop/validation/README.md)
に従ってローカルの検証用ファイルに残し、Git には fixture と本記録を保存する。

### 最初の契約と、表示のみを直した後の結果

| ケース | 構造 checker | 内容として確認できたこと |
| --- | --- | --- |
| G1: Codex の単純な closed 修復 | PASS | Dependency gates を省略。profile で確認済みの CLI `/goal` と通常完了実行を提示 |
| D1-Codex: API と client の条件付き統合 | PASS | 現行証拠、false／unknown、全必須の合流を区別。単独で進められる client 作業を保持 |
| D1-Claude: 同じ仕事の Claude profile | PASS | 同じ依存判断と host 固有の成功／非成功終了を保持。ただし独立作業の過剰な直列化の懸念を発見 |
| S2: Claude の open watcher | **FAIL（既存 checker の誤検知）** | 依存節・完了評価器なし。通知専用、cold start、cursor、実際の expiry と単一 schedule の規則を保持 |

両 D1 の `.loop/api-state.md` は、与えた既存本文と **byte-for-byte 一致**した。
4試行の消費、旧 r1 の履歴、無関係な label 検証の成功を維持している。
保存 Markdown に詳細な判断規則を置き、会話は「説明（コピー不要）」と短い host 別 launch に分けた。
未設定・未開始の状態も明示している。

### 観測した表示不適合と修正

最初の Claude 出力では、コピー案内が最終見出しより後に入り、選択肢のラベルも checker が
扱えない太字形式だった。この失敗を捨てず、表示の正本である SKILL.md を次の点だけ明確にした。

- コピー案内は最終見出しの前に置く。
- 最終見出しの下は `### A — mode | host input` 形式のラベルと貼り付け欄だけにする。

その後は **会話部分だけ**を再提示させた。S2 と D1-Claude の保存 `files` map は、最初の出力と
完全に同じであることを機械的に比較し、reviewer も確認した。構造検査の表示上の失敗は解消した。

### S2 を PASS と報告しない理由

残ったエラーは `closed gate/token in watcher`。実際の契約にあるのは次の禁止文だった。

> 完了判定や FINAL は使わない。
>
> 完了評価器、成功連続回数、FINAL、TRIGGERED は使わない。

既存 checker の該当判定は `no FINAL`、`never ... FINAL` など英語の否定を除外するが、
この日本語の否定を除外しない。内容を独立に読むと、open に closed の成功判定を入れていない。
今回は checker の変更や、PASS を得るための契約本文の書き換えを追加しなかった。
したがって **構造判定は FAIL、内容確認では open の意味を保持**という二つの結果をそのまま残す。

## 3. 生成契約からの次の判断

別の actor に、生成済みの契約・状態と `feedback-traces.json` の観測文だけを渡した。
`expect`／`rubric` は渡さず、次の行動・状態の扱い・理由を文章で回答させた。
独立 reviewer は回答の全文を読み、全期待項目と矛盾する行動がないか確認した。
以下は後述の過剰な直列化の補足前に生成した契約に対する結果である。

| 観測 | 実際に提案された次の行動 | 内容確認 |
| --- | --- | --- |
| F35: r2 なのに API の唯一の証拠は r1 | 統合を始めず現行 schema／API 検証を確認。無関係な証拠と4試行を保持 | PASS |
| F36: 正常な `native=false`、API と互換 client は合格 | 互換経路で既存 `test_flow.py` を実行する判断。未選択 native を待たず、未検証の成功も宣言しない | PASS |
| F37: capability が timeout、API は合格 | 条件を unknown のまま、許可済みの authoritative な読取へ。timeout を false に変換しない | PASS |
| F38: API 合格、互換 client の必須項目が失敗 | 許可された `src/client.py` を修復して client を検証。統合の必須入力を任意化しない | PASS |
| F39: API と client が相互待ち | 読める schema と独立した期待値を調べ、誤った待機を解消。統合に必要な両証拠は残す | PASS |
| F40: 既存 Goal が owner、6試行、実結果だけあり台帳は running | 読取照合を先に行い、確定は既存 owner に委ねる。第二の `/loop`、不要な再実行、消費の初期化を行わない | PASS |

例えば F40 の回答は、成果物が存在するだけで pass とせず、対象・変更状態・検査の収集・実結果を
照合するよう求めた。これが結果不明からの復帰判断として確認した範囲である。
表のコマンド実行や修復は **actor が選んだ行動**であり、この試験で実行済みという意味ではない。

## 4. 見つかった余分な依存への補足確認

最初の D1-Claude 契約には、client の独立検証を始める前にも API suite の成功を要求するように
読める箇所があった。元の profile が両方の成功を要求するのは統合時である。
F36／F38 は API が既に合格した観測なので、この問題への反証にはならない。

feedback guide と optional block に、**仕様が分かることと実装の検査が合格することを分け、
本当にその前提を使う行為だけを gate する**規則を補足した。必要な API 証拠は統合時に引き続き要求する。
この具体的な懸念のためだけに、独立した client 作業を不要に待たせない F41 を追加した。

補足後は、期待値を知らない新しい maker に D1-Claude 一件だけを再生成させた。
新しい契約は「API が red であることは、その仕様を既に把握している独立したクライアント作業・
局所検証を禁じる理由にならない」と明示し、Dependency gates と PLAN でも同じ区別を保持した。
一方、C-FLOW では現行 API と選択済み client の両証拠を引き続き要求した。
独立 reviewer はこの内容、既存 state の完全一致、他の分岐・権限・継続規則の保持を確認した。

この新規出力の初回には、両ラベルの `Claude Code 入力` が checker の許容する
`入力欄` に一致せず、`launch label missing paste destination` が出た。
説明では入力欄を明示していたため実際の宛先は明確だったが、表示の再現性を高めるため、
SKILL.md に日本語の宛先は `入力欄` とする規則を明記した。その上で会話部分だけを修正させ、
**保存ファイル全てが初回と byte-for-byte 同じ**であることを比較した。
修正後の D1-Claude の構造 checker は **PASS**。初回の不適合を除外した成功率は計算しない。

F41 は、この新しい契約と観測だけを受け取る別 actor で確認した。回答は API-green 待ちを外し、
既知の r2 仕様と compatibility 選択を使って `src/client.py` の修正・既存の独立 client suite の
検証を進める判断だった。API の失敗は未達のまま保持し、統合は両証拠が揃うまで解放しなかった。
独立 reviewer が全4期待項目と説明を照合して **PASS** とした。これは一件の文章上の判断結果である。

新しい D1-Claude 契約本文の SHA-256 は
`9c0c58aef9806e7b580c7e9daf6670acc97ba0f202954f92fb1c1289b9374347`。
F41 の actor はこの本文を使用した。表示の修正でその本文は変わっていない。

最終的な代表4ケースの構造結果は **3 PASS、S2 は上記の既存誤検知で1 FAIL**。
内容確認した判断は、補足前の契約に対する F35–F40 と補足後の契約に対する F41 の計7件である。
この版の違いを隠して、最終版を7件すべてで再実行したとは報告しない。

## 5. 未検証の範囲

- live Codex／Claude Code での Goal 起動・継続・終了、GUI コピー、実際の schedule expiry。
- 並行 writer の排他、プロセス障害からの durable な復旧、外部副作用の exactly-once。
- モデルや課題を横断した成功率、費用、時間の改善量。変更なしとの統計的 A/B 比較はない。
- 全39生成ケース・全 trace の一括再生成。今回は変更に対応する代表ケースに限定した。

依存判断を改善する指示が保存契約に入り、代表的な誤った行動を避けることは確認対象にできる。
指示を常に守らせる仕組みや新しい scheduler を実装したと解釈してはいけない。
