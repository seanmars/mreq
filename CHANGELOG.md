# Changelog

## Unreleased

### Changed

- 精簡 skill 的文字: 刪除同一個檔案內, 或一定會讀到的 reference 內, 已經有的規則. 行為不變.
  - `mreq-apply`: `description` 不再列出 schema. 刪除 step 4 與 "Findings from mreq-close" 中重述 step 2 與 step 4 的句子.
  - `mreq-grill`: `description` 不再列出寫回的 section. 刪除 `GRILL.md` 已經有的 3 句 (四象限的回報順序, 不建立檔案, 確認前不寫入).
  - `mreq-define`: 刪除 step 3 中重述 "Asking the user" 與 step 1 的 2 個 bullet, `## The script` 中 step 5 已經涵蓋的日期規則, 與 "Grill without a document" 中 `GRILL.md` 已經有的 1 句.
  - `mreq-close`: step 4 中 4 種不提問的情況共用的規則 (不算通過, 沒有其他情況時到 step 5) 只寫一次. 報告統一使用 "finding the user accepted", 不再使用 "accepted departure".
  - `mreq-how`, `mreq-graph`: 刪除 Guardrails 中重複的 "不執行專案的程式碼".
- `check.mjs` 不再輸出 `type` 與 `column`: `page.py` 不讀這 2 個欄位.
- `page.py` 改用標準函式庫的 `html.escape` 與 `Path.is_relative_to`. 頁面標題, 問題與 meta 裡的 `'` 現在輸出成 `&#x27;`, 顯示相同.
- `testguard.py check`: script 本身只讀一次, 而且先比對檔案大小. 之前每個變更的檔案都完整讀取 2 個檔案. `main()` 找 git root 時改用 script 內既有的 `git()` helper. 輸出不變.

### Fixed

- `mreq-apply` 的 implementer brief: "follow the design rules of that file" 的 "that file" 在 0.32.0 加入 `mreq-tdd` 的說明後, 指向 `mreq-tdd` 的 SKILL.md. 現在寫明是 `DESIGN.md`.
- `mreq-tdd`: step 6 執行相關測試, 但 "Inside mreq-apply" 說執行相關測試的 task 是 step 7. 相關測試移到 step 7.
- `mreq-govern`: "Then go to step 3" 接在 revert 的段落之後. 現在接在 batch loop 的第 9 步之後.
- `mreq-how` 與 `mreq-graph` 的 `skeleton.html`: 註解指向 `WRITING.md`, 但標記與圖例的規則在 `MERMAID.md`.

### Tests

- `## The script` 中 8 個 skill 相同的兩段, 與 `## Language` 的共用句子, 現在由 `tests/test_skills.py` 檢查.
- `check.mjs` 的 render 上限與兩份 `skeleton.html` 的 `LIMITS` 相同, 現在由 `tests/test_page.py` 檢查.

## 0.32.0

### Added

- `mreq-testguard`: 新的 skill. 寫測試或測試失敗時, 禁止為了綠燈而刪除, 跳過或弱化測試, 也禁止為了測試扭曲 production code.
  - 誰對由規格決定. 要改既有的測試時, 先附上舊斷言, 新斷言與規格的出處, 再問使用者: **Fix the code**, **Change the test** 或 **Stop**.
  - 列出禁止的做法與常見的藉口. 無法誠實變綠時, 回報紅燈.
  - 開始修改前, 先記錄已經失敗的測試 (baseline). 這些測試不由這次的工作變綠: 不 skip, 不修改, 在報告中與這次造成的失敗分開列出.
  - 新測試必須證明能抓到 bug: 修正前看到它失敗, 或故意破壞行為後看到它失敗. expected value 來自規格, 不由受測的程式碼算出.
  - 主張測試綁定實作細節時, 要用兩個假想的修改證明: 破壞行為時測試失敗, 只改內部時測試通過.
  - Production code 的禁止清單加上: 把值夾進測試期望的範圍, 丟掉造成失敗的狀態. guard 只在規格允許該狀態時才算修正.
  - 新的 `testguard.py check [--base <rev>]` 讀 git diff 與 untracked 檔案, 列出可能換取綠燈的修改: `test-removed`, `assertion-removed`, `assertion-changed`, `skip-added`, `retry-added`, `error-swallowed`, `snapshot-changed`, `test-env-check`, `gate-loosened` (CI, 測試 script 或 coverage 設定讓失敗的測試不擋 build, 例: `continue-on-error: true`, `|| true`, 降低 `fail_under`, 移除執行測試的 step). 完成前要執行, 每個 finding 都要還原或寫出理由. 它只比對 pattern, 沒有 finding 不代表沒有作弊.
  - `check` 略過內容與 script 本身相同的檔案. script 含有它要找的 pattern, 所以 skill 安裝後還沒 commit 時, 每一份複本原本會產生 2 個 `test-env-check`. 修改過的複本仍然會檢查.
  - script 無法執行時 (沒有 `uv` 或 Python, `check` 指令被拒絕, 或 exit code 2), 改成自己審查 `git diff`, 不停止工作. 報告中寫明 script 沒有執行, 原因, 以及改用人工檢查. 人工檢查的指令也被拒絕時才停止.
  - 模型可以自動呼叫. description 寫成測試的規則, 並要求在執行, 撰寫或修改測試之前載入, 不等到測試失敗. 不讀寫 `.mreq/`.
- `mreq-tdd`: 新的 skill, 用 test-first 的方式修 bug.
  - 先寫最小的失敗測試, 確認它因為 bug 的原因失敗, 再修正原因, 然後確認它通過.
  - 測試的成本太高時 (大量 harness, 脆弱的 mock, 慢的 e2e, 模糊的重現步驟), 改用最接近的可執行檢查. 沒有新測試, 好過一個壞測試.
  - 開始前載入 `mreq-testguard`, 並遵守它. 有 skill tool 時用 skill tool 載入, 這樣 Claude Code 會填入 testguard 的 script 路徑. 沒有 skill tool 時讀它的 SKILL.md. 沒有安裝時, 依照自己的 Guardrails 執行.
  - 只有使用者能呼叫 (`/mreq-tdd`). `mreq-apply` 與它的 implementer 例外: 它們修 bug 時讀這個 skill 的檔案.

### Changed

- 共用段落 "Running another mreq skill" (`mreq-define`, `mreq-grill`, `mreq-apply`, `mreq-close`) 現在只定義一次其他 skill 的檔案路徑: `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md`. 步驟只寫 skill 的名稱, 不再重複路徑和變數的說明.
  - 沒有安裝時的預設行為是停止. 步驟可以指定其他動作, 所以刻意的例外寫在引用的地方.
  - `mreq-apply` 讀 `mreq-tdd` 時只寫名稱, 路徑由這一段提供. `mreq-tdd` 沒有安裝時, 告知使用者一次, 然後繼續. orchestrate 模式的 implementer 把它寫在報告的 **Commands**.
  - `mreq-tdd`, `mreq-deepdefine` 與 implementer 的 brief 各只有一處引用, 規則不會比引用短, 所以維持原本的寫法.
- `mreq-apply`: 修 bug 的 task 改用 `mreq-tdd`: `issue` 文件的每個 task, 以及其他 schema 中修 bug 的 task (例: `mreq-close` 的 finding). 第一個這種 task 之前讀 `mreq-tdd` 的 SKILL.md, 並與 schema 規則一起遵守. 測試的規則由 `mreq-tdd` 讀入, `mreq-apply` 不直接讀 `mreq-testguard`. orchestrate 模式的 implementer 也一樣: 需要問使用者時改成回報 **Blocked**, 並在 **Commands** 列出修正前失敗與修正後通過的執行結果, 修改前就失敗的測試, 與保留的 finding. 沒有安裝 `mreq-tdd` 時照常執行.
- `## The script` (8 個執行 script 的 skill): 變數沒有代入時的錯誤說明補上 Git Bash. Git Bash 把 `/scripts/...` 改寫成 Git 安裝目錄下的路徑 (例: `C:/Program Files/Git/scripts/`), 原本的說明只涵蓋 `/scripts/` 與 drive root.

## 0.31.1

### Fixed

- `mreq-how`: `description` 沒有加引號, 而且內容有 `: `, 所以 YAML parser 把它讀成巢狀的 mapping. `npx skills add` 因此跳過這個 skill (`YAML parse error: Nested mappings are not allowed in compact mappings`). 0.31.0 有這個問題. 現在 `--detail` 的說明改用括號. `tests/test_skills.py` 新增檢查: 沒有加引號的 front matter 值不能有 `: ` 或 ` #`.

## 0.31.0

### Added

- `mreq-deepdefine`: 新的 skill. 對同一個需求依序執行 `mreq-terms`, `mreq-pro`, `mreq-define`, 所以只需要輸入 1 個指令: `/mreq-deepdefine <request>`.
  - 它只規定順序, 以及每個階段交給下一個階段的內容. 規則仍然在這 3 個 skill 自己的 SKILL.md, 它讀檔案並照做. 所以這 3 個 skill 都要安裝.
  - 階段之間不停頓, 也不問是否繼續. 第一個要回答的問題來自 `mreq-define`.
  - `mreq-define` 階段同時使用兩個結果: `mreq-pro` 的結果, 與 `mreq-terms` 的結果 (不適合的術語, 選定的問題, 沒提到的事).
  - 只有使用者能呼叫.
- `mreq-define`: 開頭的檢查加上 `mreq-deepdefine`. 由它接續時, 不停止.

### Changed

- `mreq-how`: 移除 `--plain`, 新增 `--detail`, 預設的讀者反轉.
  - 不加 style (預設): 寫給用功能認識產品的讀者. 頁面用功能名詞, 不放路徑, `path:line` 與程式碼名稱. 這是以前 `--plain` 的頁面.
  - `--detail`: 輸出更多資訊, 寫給要修改程式碼的工程師. 頁面引用 `path:line`, 用程式碼裡的名稱, 並有 Where Things Live. 這是以前預設的頁面.
  - `--plain` 不再是 style. 輸入它時, `mreq-how` 會問讀者是誰.
  - explorer 預設回報 Reader names. prompt 有 `Reader: detail` 時不回報.

### Fixed

- `mreq-govern`:
  - 建立 worktree 的做法改成 `git worktree add <path> -b refactor/architecture-governance`, 再進入它. 在 Claude Code 用 `EnterWorktree` 的 `path` 參數進入: 用 `name` 參數時, 它會在 repository 裡面建立另一個 branch, 而且預設從 `origin` 建立. agent 不能切換到 worktree 時, 給出路徑, 請使用者從那裡啟動. agent 不能寫入工作目錄以外時, 不提供 **New worktree**.
  - 驗證指令在 baseline 就失敗時, 把每個失敗記進 `BASELINE.md`, 不修正, 也不停止. Hard constraint 4 與 `/goal` 的條件改成: 不能有 `BASELINE.md` 沒有列出的失敗. 專案沒有的檢查 (`none`) 不執行.
  - Hard constraint 2 不再與 **This checkout** 矛盾.
  - 續跑改用 branch 判斷: 目前的 branch 是 `refactor/architecture-governance` 時就是續跑. 有 `TASKS.md` 時從選 task 開始, 沒有時從 Phase 0 開始. branch 已經存在, 但目前的 checkout 不在它上面時, 告訴使用者 worktree 的路徑, 然後停止. 以前用 `PROGRESS.md` 判斷, 但它在第一個 batch 完成後才存在.
  - Hard constraint 7: 遷移 caller 時, 可以修改測試的 import 與 setup. assertion 不能修改.
- `mreq-apply`:
  - step 5 寫明要執行的測試: 文件的測試指令, 否則 README 或 agent instruction files 的. 都沒有測試指令時, 每個 task 自己的檢查就是證明: 設成 `done`, 並在 Handoff 寫明沒有找到測試指令. orchestrate 模式相同.
  - 還沒開始的文件: 把當時已經修改的檔案記成 Handoff 的 `Baseline: <path>, ...`. 這些檔案的修改不再被當成中斷的工作, verifier 也不 audit 它們, 除非 task 引用. 每次改寫 Handoff 都保留這一行.
  - 收到 findings 時, 先寫成 task 並把狀態設回 `active`, 再顯示 progress.
  - 只有樣板的文件: 不再提供 **Grill it**. 只說明 `/mreq-define <request>` 可以開始新文件.
- `mreq-how`, `mreq-graph`: guardrail 改成「不執行會寫入檔案或執行專案程式碼的指令」. 唯讀的搜尋與唯讀的 git 指令 (`log`, `blame`, `show`) 可以使用. `mreq-how` 的 `EXPLORER.md` 也寫明這一點.
- `mreq-close`: 使用者給相對路徑時, `Closing:` 這一行由 agent 自己換算成絕對路徑. 刪除 "When a check needs a script, run it inline" 這一句.
- `mreq-define`: `mreq-pro` 的敘述改成「不一定讀過程式碼」. `mreq-pro` 本身沒有禁止讀程式碼.
- `receiving-code-review`: 加上上游 [obra/superpowers](https://github.com/obra/superpowers) 的 `LICENSE` (MIT). 刪除只適用於原作者的引用.
- "When a tool call is denied": 「add one allow rule」改成「give the user one allow rule」, agent 不會自己把 rule 加進設定檔. script 的 allow rule 收窄成 `Bash(uv run *scripts/mreq.py*)` 與 `Bash(uv run *scripts/page.py*)` (`PowerShell(...)` 相同). 舊的 rule 仍然有效.
- README: 刪除 `mreq-define` 說明裡殘留的文字, 目錄結構補上 `mreq-apply/DESIGN.md`.

## 0.30.0

### Changed

- `mreq-define`: 新增 2 條設計準則, 寫在 `## Design rules`.
  - **Don't overdesign**: 只為使用者確認的 Goal 設計. 建議能達成它的最簡單設計. 沒有人提出的用途, 不加選項, 設定, 層或 abstraction.
  - **Don't reinvent the wheel**: 建議新東西之前, 依序找已經存在的: 專案的程式碼, 專案已有的 dependency, 標準函式庫或平台. 新增 dependency 與修改既有的程式碼都是使用者的決定, 在訪談時問. 仍然建議重寫已經存在的東西時, 理由寫進 Decided.
  - 準則用在 4 個地方: 讀程式碼時找可以沿用的東西 (step 1), 訪談時推薦的答案 (step 3), `## Tasks` (step 5), 與不寫文件的實作. 每個 task 寫出它沿用的東西 (`path:line`, dependency 或函式), 因為 `mreq-apply` 只讀文件.
  - `EXPLORER.md` 的回報新增 `### Reuse`: explorer 列出已經完成部分工作的程式碼, dependency 與標準函式庫功能.
- `mreq-apply`: 新增與 `mreq-define` 相同的 2 條設計準則, 寫在新的 `DESIGN.md`. 它們管實作時寫的程式碼.
  - **Don't overdesign**: 只寫 task 需要的程式碼. task 與 Decisions 都沒有要求的選項, 設定, 層或 abstraction 不加.
  - **Don't reinvent the wheel**: 寫新程式碼之前, 依序找已經存在的: task 寫出的東西, 專案的程式碼, 專案已有的 dependency, 標準函式庫或平台. 文件沒有寫出的 dependency 是超出範圍的工作: 加入之前先停止並詢問.
  - 準則只寫一次. `SKILL.md` 的 step 4 與 `IMPLEMENTER.md` 都要求在第一個 task 之前讀 `DESIGN.md`. orchestrate 模式的 orchestrator 不寫程式碼, 所以它不讀這個檔案.

## 0.29.0

### Changed

- 給使用者輸入的指令一律寫成 `/mreq-xxx`, 不再另外寫 Codex 的 `$mreq-xxx`. 只限使用者呼叫的 skill 仍接受任何前綴, 或直接點名.

## 0.28.0

### Added

- `receiving-code-review`: 收到 code review 的意見時使用. 先對照 codebase 驗證每一項意見, 再實作. 意見不清楚時先問, 不實作任何一項. 意見在技術上錯誤時, 用技術理由反駁. 不使用客套的同意或感謝. 模型可以自動載入它.

## 0.27.0

### Added

- `mreq-govern`: 長時間自主重構整個 codebase, 降低架構的 entropy. 只有使用者能呼叫, 適合搭配 `/goal`. 可以給一個路徑或領域限制範圍.
  - 開始時問一次工作位置: 新的 worktree 與 branch `refactor/architecture-governance` (推薦), 或在目前的 checkout 建立 branch (只在 `git status` 乾淨時提供). 已經有 `docs/architecture/PROGRESS.md` 的非預設 branch 視為續跑, 不再問.
  - Phase 0 只讀不改: 寫出 `docs/architecture/` 的 `MAP.md`, `DEPENDENCIES.md`, `STATE_OWNERSHIP.md`, `ENTROPY_INVENTORY.md`, `BASELINE.md` (含驗證指令) 與 `TASKS.md`. task 以 value ÷ risk 評分.
  - 每個 batch: 找出全部 caller, 比較至少兩個設計, 補 characterization test, 遷移, 刪除舊實作, review diff, 執行 build, type check, lint 與全部測試, 加上防止退化的自動檢查, 最後 commit 並更新紀錄. 3 次內修不好時, 只丟棄這個 batch 的變更, 標記 `reverted`.
  - 產品決策, 重大架構變更, 破壞相容的遷移, 資料或 schema 變更不實作, 寫進 `PENDING_DECISIONS.md`. batch 之間不問使用者.
  - 不 push, 不 merge 到預設 branch, 不用 `--no-verify`.
  - agent 有 `/goal` 指令 (例: Claude Code), 而且對話裡還沒有指名 mreq-govern 的 `/goal` 時, 問是否搭配 `/goal`. 與工作位置的問題一起問. 選 **Use /goal** (推薦) 時, 完成工作位置的設定, 給出可複製的 `/goal` 指令, 然後停止. 下一輪從 Phase 0 開始; 續跑時從選 task 開始. skill 是只有使用者能呼叫, 模型不能自己載入它. 所以要先執行 `/mreq-govern`, 再輸入 `/goal`.
  - 結束時, 每個不是 `done` 的 task 都移到 `PENDING_DECISIONS.md`: `blocked` 放在它等待的決策下, `reverted` 寫出失敗原因, 剩下的 `todo` 寫出分數與沒有做的原因. 然後在最後一次修改之後, 再執行一次 build, type check, lint 與全部測試, 並顯示輸出. 這兩項對應 `/goal` 的條件.
- `mreq-setting`: 顯示或修改專案的 mreq 設定. 只有使用者能呼叫. 目前只有 `orch` 一個設定.
  - `/mreq-setting orch --on` 讓 `mreq-apply` 在這個專案預設使用 orchestrate 模式, 不需要每次加 `--orch`. `--off` 關閉. 不加 flag 時只顯示目前的值.
  - 設定存在專案根目錄的 `.mreq/settings.json`. 每個 agent 的 skill 都讀這一份. 檔案不存在時, 每個設定都是 off.
  - 設定是個人設定, 不進版控. `mreq.py` 寫入設定之前, 先確認 `.mreq/.gitignore` 有 `settings.json` 這一行: 檔案不存在時建立它, 存在時保留原有的內容並加上這一行.
  - `mreq.py` 新增 `setting orch [--on|--off]` 指令, 它是唯一寫這個檔案的程式. 設定檔不是合法的 JSON object 時, 指令不覆寫它, 只回報錯誤.
  - 設定是 on 時, `mreq.py progress` 多印一行 `Orchestrate: on`. `mreq-apply` 只依這一行判斷, 不自己讀設定檔, 所以不多一次 tool call. 設定檔無法讀取時, `progress` 印出 `Warning:`, 設定當作 off.
  - 單次不使用這個模式: `/mreq-apply [<path>] --no-orch`, 或在對話裡要求. 它優先於設定, 也優先於 `--orch`.
  - 其他 skill 自動接續 `mreq-apply` 時 (例: `mreq-close` 帶 findings 交回), 設定同樣有效.
- `mreq-apply` 的 orchestrate 模式: `/mreq-apply [<path>] --orch`. 主 agent 是 orchestrator, 只管理文件. 每個 phase 由一個 subagent 實作, 再由另一個 subagent 驗證.
  - 開啟方式: 輸入有 `--orch`, 使用者在對話裡用自己的話要求這個模式 (例: "orch mode", "用 orchestrator", "交給 subagent 做"), 或專案的 `orch` 設定是 on (見 `mreq-setting`). 這些字只出現在文件, findings 或工作的主題時不開啟. 無法判斷使用者是否要求時, 視為沒有要求. 開啟時, 進度訊息會說明. 已知的限制: Claude Code (2.1.332) 目前不會顯示 `mreq-apply` 的進度訊息, 畫面只有一行摘要; 這在 orchestrate 模式之前就存在.
  - phase 是 `## Tasks` 裡一個 `### ` 標題底下的 task. 第一個標題之前的 task 自成一個 phase. 沒有標題時, 全部 task 是一個 phase.
  - 證明修改之前的程式碼的 task 永遠自成一個 phase: `refactor` 的 pin task (第一個 task), 與 `issue` 的重現 bug 和確認 root cause (前兩個 task). 文件把其他 task 放在同一個 phase, 或沒有標題時, orchestrator 把那個 phase 拆成兩個: 先這些 task, 再其他 task. verifier 在整個 phase 完成後才檢查, 所以它們與修改在同一個 phase 時, 它無法在修改前的程式碼上執行 pin 或 Repro.
  - `issue`: implementer 完成 phase 之後, orchestrator 先把它回報的 **Root cause** 寫進 `## Root Cause`, 再派 verifier. verifier 對照程式碼檢查這個原因; `## Root Cause` 還寫著 `Not verified yet` 是 finding. Repro 在修正之前的 phase 要顯示 Actual (bug 存在), 在有修正的 phase 與它之後的每個 phase 要顯示 Expected.
  - 只有 orchestrator 寫文件: 打勾, `## Handoff`, `## Root Cause`, `## Open` 與 `update`. implementer 與 verifier 不修改 `.mreq/` 的任何檔案.
  - 迴圈的規則寫在 `ORCHESTRATOR.md`. orchestrator 在派第一個 subagent 之前完整讀它; 取下一個 phase 時, 迴圈不在 context 裡的話, 再讀一次. 模式關閉時, `mreq-apply` 不讀這個檔案.
  - implementer 讀 `IMPLEMENTER.md`, verifier 讀 `VERIFIER.md`. verifier 只拿到文件路徑, phase 與 implementer 修改的檔案清單, 不拿到 implementer 的結論. 清單的每一行只有路徑與 `created`, `changed` 或 `deleted`. implementer 為了檢查修改後又還原的檔案不在清單裡, 寫在它的 **Commands**.
  - verifier 判定 `pass` 時, orchestrator 才把這個 phase 的 task 打勾. 判定 `fail` 而且有 finding 時, finding 交給 implementer 修正. 同一個 phase 第二次因為 finding 驗證失敗時, 問使用者: 再試一次, 自己實作, 或停止. 次數只在這一次執行內計算, 沒有 finding 的 `fail` 不計入.
  - verifier 在 **Not run** 的每一項寫出原因: `denied` (指令被拒絕), `cannot reproduce` (檢查需要專案現在沒有的狀態, 例: 修改之前的程式碼), 或 `no safe path` (檢查會寫入檔案, 而且指令不接受新的路徑). `fail` 沒有 finding 時, orchestrator 依原因處理. 有 `denied` 時, 依指令被拒絕的情況停止. 只有其他兩種時, 不再派 verifier, 也不在 verifier 的 prompt 加指示, 問使用者: 自己實作 (**Work it here**), 接受閱讀的結論 (**Accept by reading**), 或停止. verifier 不建立檔案, 所以不用副本重現檢查.
  - 兩份 brief 寫明指令從專案根目錄 (有 `.mreq/` 的目錄) 開始, 所以指令不加路徑: 不用 `cd`, `git -C <path>` 或 `git -c <setting>`. 理由也寫在 brief: allow rule 以指令開頭的字比對, `git -C <path> status` 對不上 `git status` 的 rule.
  - 檢查會寫入檔案時, verifier 把它指到專案內的新路徑, 檢查後刪除那個檔案. 刪除被拒絕時, 檔案寫在 **Left behind**: 它不進 **Not run**, 也不影響 verdict.
  - orchestrator 讀到一份回報後, 在處理它之前, 先把 implementer 的 **Follow-ups** (`- Follow-up: <what>`) 與兩份回報的 **Left behind** (`- Follow-up: remove <path>`) 寫進 `## Open`. 接下來是提問, 驗證失敗或停止時也會寫, 所以失敗的嘗試找到的 bug 不會遺失.
  - verifier 在 **Not asked for** 回報文件沒有提到, 但程式碼加上的行為 (接受的輸入, 輸出, 錯誤訊息的文字). 程式碼的寫法 (helper 函式, 名稱, 多一個測試案例) 不回報. `pass` 時, orchestrator 把每一項寫進 `## Open`, 格式是 `- Follow-up: <what>`, 並寫明文件沒有要求. `fail` 時不寫: 程式碼還會修改. `## Open` 已經有的項目不重複寫.
  - `pass` 時, orchestrator 在 `## Handoff` 為這個 phase 加一行 `Verified: <phase>: <path> <created|changed|deleted>, ...`. 整個執行不 commit, 所以後面的 verifier 會看到前面每個 phase 的修改. verifier 只稽核不在 prompt 的清單, 也不在 `Verified:` 行的變更檔案; 只有 `Verified:` 行提到的檔案, 在這個 phase 的 task 引用它時才讀. 這避免成本隨 phase 數的平方成長.
  - 使用者選 **Accept by reading** 時, orchestrator 在 `## Handoff` 為每個沒有執行的檢查加一行 `Not run: <phase>: <check>: <reason>`.
  - 這個模式下每次改寫 `## Handoff`, 都原文保留 `Verified:` 與 `Not run:` 開頭的每一行: `pass` 之後, **Work it here**, 停止時, 與 Step 5. 一般模式改寫 `## Handoff` (Step 4, Step 5 與停止時) 也原文保留既有的 `Not run:` 行, 避免 `mreq-close` 帶 finding 交回 `mreq-apply` 或改用一般模式續跑時遺失. `mreq-close` 會跳過 `done` 文件的 task 檢查, 所以只有 Handoff 能說明某個檢查沒有執行過. `mreq-close` 在刪除文件前收集 `Not run:` 行, 並在報告列出每個檢查與原因.
  - subagent 不能問使用者. implementer 遇到問題時停止並回報, orchestrator 問使用者後再派發; 使用者選 **Stop** 時停止. implementer 回報的是被拒絕的指令或 Edit 時, orchestrator 不問使用者, 也不再派 implementer: 它給出那個指令或路徑, 然後停止.
  - orchestrator 不讀程式碼, 不執行專案的程式碼. 例外是使用者選 **Work it here** 的 phase: 這個 phase 離開迴圈, orchestrator 先讀文件引用的程式碼並執行 `git status` 與 `git diff`, 再依 Step 4 自己實作. 沒有 verifier 檢查這個 phase, 所以它沒有 `Verified:` 行. 它修改了之前的 `Verified:` 行提到的檔案時, orchestrator 從那一行移除這個檔案: 下一個 verifier 會略過這種行提到的檔案, 而沒有 verifier 稽核過檔案現在的內容.
  - verifier 執行過測試指令而且通過, 之後也沒有修改程式碼時, 這次執行就是 `done` 的依據, 不重跑. 之後 orchestrator 自己實作過一個 phase 時, 它依 Step 5 執行測試. 使用者選 **Accept by reading** 的 phase, 沒有執行的檢查是測試指令時, 不設 `done`; 沒有執行的只是某個 task 自己的檢查時, 可以設 `done`.
  - agent 不能 spawn 可以寫入檔案的 subagent 時, 模式關閉: 每個 Step 照原本的寫法執行, 包含 Step 2 的讀程式碼與 `git status`, `git diff`.

### Changed

- `mreq-define` 寫文件時, task 可以分成能各自檢查的階段時, 用 `### <phase 名稱>` 標題分組. task 編號跨 phase 連續. 4 個 task 以下, 或沒有這種階段時, 不寫標題. `refactor` 與 `issue` 是例外.
- `refactor` 的 template 有兩個 phase 標題: `### Pin` 與 `### Refactor`. `issue` 的 template 也有兩個: `### Reproduce` (重現 bug, 確認 root cause) 與 `### Fix` (修正, 執行相關測試). `mreq-define` 一律保留這兩個標題, 並改用文件的語言命名: 第一個 phase 只放對照修改之前的程式碼來證明的 task, 修改程式碼的 task 在之後的 phase.
- `mreq-grill` 修改 `## Tasks` 時保留 `### ` 標題, 新 task 放在所屬的 phase 底下. `refactor` 與 `issue` 文件的第一個 phase 不放其他 task.
- `mreq-apply` 收到 `mreq-close` 的 findings 時, 文件有 `### ` 標題的話, 把 findings 放在最後一個新標題底下.
- `mreq-apply` 的 `argument-hint` 改為 `[<path>] [--orch|--no-orch]`.
- `mreq-close` 的 Step 3 與 `mreq-apply` 的 verifier 使用相同的稽核規則:
  - "沒要求的內容" 只列程式碼加上的行為 (接受的輸入, 輸出, 錯誤訊息的文字). 程式碼的寫法不列. `## Open` 已經有的項目也不列: 它本來就會進報告.
  - 檢查會寫入檔案時, 新路徑在專案內, 檢查後用一個指令刪除檔案. 刪除被拒絕時, 只在報告列出檔案.
  - 需要修改之前的程式碼的檢查 (例: `refactor` 的 pin 的第一次執行, `issue` 在修正之前的重現) 不執行, 也不建立副本. 它不詢問使用者, 只列在報告裡, 而且不算通過.
  - `issue` 的 Repro 在 close 時要顯示 Expected.

## 0.26.0

### Changed

- `mreq-define` 可以直接使用 `mreq-pro` 或 `mreq-terms` 的結果. 對話裡有其中一個的結果, 而且使用者沒有給需求 (或給的就是那個新 prompt) 時, 需求是最新一個結果裡的 prompt, 加上使用者之後要求的修改. 結果已經回答的事不重新回答, 也不問使用者. 重述時術語保留原文.
- 結果來自 `mreq-terms` 時:
  - Step 3 問它列出的 "沒提到的事", 對話裡已經決定的不問. 沒有使用者的回答, 不加進範圍.
  - prompt 可能是不只一個問題時, 它選定的那一個寫進 Assumptions, 除非使用者已經確認.
  - 它說不適合的術語不使用, 改用它給的術語.
- 結果來自 `mreq-pro` 時:
  - 不重新回答四題.
  - Step 1 照常讀程式碼. `mreq-pro` 不讀程式碼, 所以它的答案與程式碼衝突時, 以程式碼為準, 並在重述時說明.
  - Step 3 問 `mreq-pro` 留給使用者, 而且對話裡還沒回答的問題. 要用 prototype 決定的選擇不問使用者.
  - Step 4 保留 prompt 的方法, 工具與 pass/fail 條件, 不改寫成 agent 自己的話. pass/fail 條件寫進 Goal. crux 的做法, 原始資料, 方法與工具, 要 prototype 的選擇寫進 Decided. 刪除或縮小的部分寫進 Out of scope.
  - 每個要 prototype 的選擇是一個 task, 排在依賴它的 task 之前. pass/fail 條件是最後一個 task 的檢查方式.
- `mreq-define` 的 `argument-hint` 改為 `[<request>]`.
- `mreq-pro` 的結尾多一行提示: 接著輸入 `/mreq-define` (不給需求), 就會用新 prompt 開始工作.
- `mreq-terms` 結尾的提示多一個下一步: `/mreq-define` (不給需求).
- `docs/mreq-flow.html` 的 skill 交接圖補上缺少的交接: `mreq-terms` 與 `mreq-pro` 的提示, `mreq-define` 與 `mreq-close` 只給出 `/mreq-apply <path>` 的情況, 以及 `mreq-apply` 在 template 文件選 `Stop` 的情況.
- `docs/mreq-flow.html` 對照每個 skill 的檔案重寫.
  - 新增: 8 個 skill 的一覽表與常見的走法; "需求的來源" 一節; `mreq-close` 哪些檢查要執行的圖; "頁面與 build" 一節; 各 skill 確認題的對照表, 以及各 skill 被拒絕時另外做的事.
  - 修正: Claude Code, Grok 與 Antigravity 都讀 `disable-model-invocation`, 不是只有 Claude Code.
  - 修正: `mreq-define` 的 Step 5 補上 `feature` 的 `In:`; `mreq-grill` 的入口補上焦點與路徑的判斷.
  - 修正: 典型 session 裡, `mreq-close` 不重跑 `mreq-apply` 已經驗證的測試指令與 task 檢查.
  - 修正: `Unknown skill` 只用指出的名稱重試一次; `mreq-how` 的 explorer 也不執行專案程式碼.
  - 刪除 skill 沒有寫的說法, 例: "完成時不提醒 commit".

## 0.25.0

### Added

- `mreq-terms`: 使用者有想法, 但缺少專家的術語與知識時使用. 只有使用者能呼叫: `/mreq-terms [<prompt>]`.
  - 從使用者的情境開始: prompt, 對話裡已有的內容, 以及 prompt 提到的檔案與程式碼. 每個術語都要對應到這些材料.
  - prompt 可能是不只一個問題時, 先列出 2 到 3 個問題, 每個附一個術語與分辨它的跡象.
  - 給出 5 到 12 個術語: 意思, 對應的部分, 專家知道而使用者該知道的事, 一個附連結的實際案例, 能向 agent 要求什麼.
  - 另外給出: 看起來對但不適合的術語, 2 到 3 個相鄰領域, 使用者沒提到但該在意的事.
  - 最後用術語改寫 prompt. 只換用詞, 不改變工作內容.
  - 每個連結都要打開確認; 無法確認的引用要刪除. 不自創術語. 兩個社群用詞不同時, 兩個都給.

### Changed

- `mreq-pro` 回到 0.23.0 的流程: 四題, 新 prompt, 刪除清單. 它不再教術語, 不讀檔案, 也不打開網頁. 0.24.0 加入的術語流程移到 `mreq-terms`.
- `mreq-pro` 沒有收到 prompt, 而且對話裡有 `mreq-terms` 的結果時, 改寫那個結果裡的 prompt (最新的一個, 加上使用者之後要求的修改). 它保留術語, 並把 `mreq-terms` 列出的 "沒提到的事" 放進給使用者的問題, 不放進工作內容. `mreq-terms` 的結尾會提示這個用法.

### Removed

- `mreq-pro` 的 `--no-terms`. `argument-hint` 改回 `[<prompt>]`.

## 0.24.0

### Changed

- `mreq-pro` 預設會教術語, 並用術語改寫 prompt.
  - 從 prompt 與它提到的檔案和程式碼開始, 不從摘要開始.
  - prompt 可能是不只一個問題時, 先列出 2 到 3 個問題, 每個附一個術語與分辨它的跡象. 然後選最可能的一個, 並說明原因.
  - 四題之後多三題: 8 到 12 個術語 (意思, 對應 prompt 的哪一部分, 一個附連結的實際案例, 能向 agent 要求什麼), 2 到 3 個相鄰領域, 使用者沒提到但該在意的事.
  - 每個連結都要打開確認. 無法確認的引用要刪除. agent 沒有開網頁的 tool 時, 不給引用.
  - 新 prompt 用術語取代原本的白話描述, 但不能因為術語而增加工作. 沒提到的事只能列為給使用者的問題.
  - 結尾多一份清單: 哪個片語換成了哪個術語.
- `mreq-pro` 加上 `--no-terms`: 跳過上面三題, 不打開網頁, 只在看不懂 prompt 時才讀檔案. `argument-hint` 改為 `[--no-terms] [<prompt>]`.

## 0.23.0

### Changed

- 每個 skill 都帶著自己需要的檔案, 不再讀取其他 skill 的目錄. 可以只安裝部分 skill.
  - `mreq-define`, `mreq-grill`, `mreq-apply`, `mreq-close` 各有一份 `scripts/mreq.py`. `mreq-define` 另有 `templates/`. `mreq-define` 與 `mreq-grill` 各有一份 `GRILL.md`.
  - `mreq-how` 與 `mreq-graph` 各有一份 `scripts/page.py`, `scripts/check.mjs`, `vendor/` (Pele) 與 `MERMAID.md`.
  - script 的路徑是 `${CLAUDE_SKILL_DIR}/scripts/<script>`, 不再有 `/../mreq-shared`. `page.py` 的第一個參數仍然是 `how` 或 `graph`.
- `page.py` 只讀自己 skill 的 `skeleton.html`. 參數與 skill 不符時 (例: 用 `mreq-how` 的 `page.py` 執行 `graph build`), build 失敗, 並指出要用哪一個 skill 的 `page.py`.
- 只有 `mreq-define` 的 `mreq.py` 能執行 `new`. 其他 skill 的 `mreq.py` 沒有 `templates/`, 執行 `new` 時會指出要用 `mreq-define` 的 script.
- 交接的目標 skill 沒有安裝時, skill 告知使用者要安裝哪一個 skill, 然後停止.
- 多個 skill 使用的檔案放在 repository 的 `shared/`. `tools/sync.py` 把它們複製到各 skill; `tools/sync.py --check` 與測試會檢查每份複本和來源相同.

### Removed

- `mreq-shared` skill. 用 `npx skills` 安裝過舊版時, 先執行 `npx skills update`, 再執行 `npx skills remove mreq-shared` (安裝時用了 `-g` 就加 `-g`). 順序不能反過來: 舊版的 skill 還需要 `mreq-shared`. 留著不會造成錯誤, 但沒有 skill 會使用它. 用 Claude Code plugin 安裝時, 只需要更新 plugin.

## 0.22.0

### Added

- 只限使用者呼叫的 skill (`mreq-define`, `mreq-close`, `mreq-how`, `mreq-graph`, `mreq-pro`, `mreq-shared`) 加上 `agents/openai.yaml`, 內容是 `allow_implicit_invocation: false`. Codex 不讀 `disable-model-invocation`, 改讀這個設定.
- `mreq-shared` 加上 `disable-slash-command: true`. Antigravity 用這個設定把它從 slash command 中移除.
- `mreq-pro` 加上 `argument-hint`. agent 沒有替換 `$ARGUMENTS` 時, prompt 就是使用者在呼叫 skill 時給的文字.
- `.gitattributes` 讓文字檔一律使用 LF.

### Changed

- 新的共用段落 "Running another mreq skill" (`mreq-define`, `mreq-grill`, `mreq-apply`, `mreq-close`): 交接到另一個 skill 時:
  - 有 skill tool 的 agent (Claude Code), 用 skill 清單裡顯示的名稱呼叫. 用 plugin 安裝時是 `mreq:mreq-apply`. 收到 `Unknown skill ... Did you mean` 時, 用建議的名稱重試一次.
  - 沒有 skill tool 的 agent (Codex, Grok, Antigravity), 讀取 `../mreq-<name>/SKILL.md` 並照著執行.
  - 只有在呼叫被拒絕之後, 才禁止自己讀取 SKILL.md.
- 只限使用者呼叫的 skill 接受每種呼叫方式: `/mreq-x`, `/mreq:mreq-x`, Codex 的 `$mreq-x`, 或直接點名. 原本只接受 `/mreq-x`.
- 給使用者的指令依照 agent 的寫法: Codex 寫 `$mreq-close <path>`, 其他 agent 寫 `/mreq-close <path>`.
- "Asking the user" 列出各 agent 的提問 tool (`AskUserQuestion`, `ask_user_question`, `ask_question`, `request_user_input`). 一個問題的選項比 tool 能接受的多時, 這一題改用純文字提問. tool 回傳錯誤後, 這個對話的其餘問題都改用純文字.
- 只有 Claude Code 會附上 allow rule. 其他 agent 只回報被拒絕的指令或路徑.
- explorer subagent 列出各 agent 的類型: Codex 的 `explorer`, Grok 的 `explore`, Antigravity 的 `research`.
- README 依 agent 列出安裝指令, 安裝位置與呼叫方式.

### Fixed

- 用 plugin 安裝時, skill 交接會先出現 `Unknown skill: mreq-apply` 失敗, 然後才用 `mreq:mreq-apply` 重試成功.
- 在 Codex, Antigravity, 以及 Grok 的交接中, `${CLAUDE_SKILL_DIR}` 不會被替換, 所以 script 指令會失敗. 現在 skill 要求在執行第一個指令之前自行替換成絕對路徑. 任何還含有 `${` 的指令都不能執行.
- 共用檔的路徑改用 `${CLAUDE_SKILL_DIR}` 寫成完整路徑: `GRILL.md`, `MERMAID.md`, `WRITING.md`, `EXPLORER.md`, 以及交接時讀取的 SKILL.md. 原本寫 "`../mreq-shared` from this skill's directory", 要由 model 自己組出路徑, 可能被當成相對於專案根目錄. 「不使用含有 `${` 的路徑」的規則也擴大到讀檔. `WRITING.md` 不會被替換變數, 所以改成以 SKILL.md 給的路徑為準.
- 其他 agent 沒有替換 `${CLAUDE_SKILL_DIR}` 時, skill 會說明去哪裡找 SKILL.md 的路徑: Codex 的 `<path>`, Grok skill 清單的 `Absolute path`, 或 model 自己讀檔時用的路徑. 錯誤訊息中的路徑以 `/../mreq-shared` 開頭時, 表示變數是空的, 要補上路徑後重新執行. script 路徑不存在 (`Failed to spawn`, `can't open file`) 不是換用 `python` 的理由.
- sandbox 封鎖 `uv` 時, 每個 script 指令都會先失敗一次. 現在第一次成功的 runner 會用在同一個對話的其餘指令. Windows 上 Microsoft Store 的 `python3` stub 也視為找不到.

## 0.21.0

### Added

- `mreq-pro`: 改寫 prompt, 要求頂尖專家的做法: 更深, 不是更大. 先簡短回答四個問題: 關鍵難點, 原始資料, 方法與工具, 事先定義的外部驗證. 不了解領域時, 詢問使用者, 不猜測. 再把新 prompt 放在一個 code block. 新 prompt 的範圍不大於原本的 prompt, 要求 agent 用實驗決定能實驗的選擇, 並把產品或偏好的選擇列為問題. 最後逐行列出刪除或縮小的部分與原因. 只有使用者能呼叫: `/mreq-pro [<prompt>]`.

## 0.20.0

### Changed

- `mreq-close` 核對 `done` 的文件時, 如果 `## Handoff` 寫了驗證方式, 不再重跑測試指令與 task 自己的檢查, 也不從 README 或 agent 指示檔找測試指令. `mreq-apply` 只在 task 全部勾選而且相關測試通過時才設定 `done`. Handoff 只寫完成, 沒寫怎麼驗證時, 不適用. `issue` 的 repro 與 `refactor` 的 Behavior Pin 仍會執行. 報告會寫出沒重跑的檢查與 Handoff 寫的驗證方式, 不算通過.

## 0.19.0

### Added

- `mreq-grill` 第一輪可以指定焦點: `/mreq-grill [<path>] [<focus>]`, 例: `/mreq-grill <path> 錯誤處理`. 四象限仍然全部掃描. 每個象限先處理焦點, 問得更深, 並先回報焦點的發現. 第一個字是 `.mreq/` 底下的檔案路徑時, 它是文件路徑, 其餘是焦點; 否則整段輸入都是焦點. 規則寫在 `mreq-shared/GRILL.md` 的 "A focus", 所以 `mreq-define` 的 "先 grill, 不寫文件" 也適用.

### Changed

- `mreq.py progress` 多印一行 `Status: <status>`. front matter 的 `status` 或 `schema` 不合法時, 再多印 `Warning:` 行. 只安裝部分 skill 時, 必須同時更新 `mreq-shared`.
- `mreq-apply` 從 `progress` 的 `Status:` 行取得 status. 使用者給路徑時, 不再另外執行 `list`. `progress` 印出 `Warning:` 行時, 在進度訊息裡告訴使用者.
- `mreq-define` 把 "需求只是在問程式碼怎麼運作" 的詢問 (`Explain it` 或 `Treat it as a task`) 從 Step 2 移到 Step 1 的開頭. 它在執行任何指令或讀任何程式碼之前發生, 只依照需求的文字判斷.
- `mreq-close` 的 Step 1 與報告, `mreq-how` 的報告改為清單格式. 規則內容不變.
- 用詞統一: 挑選文件時一律寫 "Never pick one yourself"; `mreq-how` 與 `mreq-graph` 的 "Before the yes" 改為 "Before the user confirms".

### Fixed

- `mreq-define` 寫 `feature` 文件時, 補上 `## Scope` 的 `In:` 要寫什麼. 原本只有 `Out:` 的規則, 但 `mreq-apply` 只實作 `In:` 列入的範圍.
- `mreq-define` 不寫文件的流程: `issue` 兩次修正失敗後, 補上 "先說明並重新驗證 root cause, 再做第三次修正", 與 `mreq-apply` 一致.
- `mreq-how` 的 explorer 補上不可執行專案的程式碼, 與 `mreq-how` 的 Guardrails 一致.
- `mreq-apply` 的 description 補上 `mreq-grill` 的交接; `mreq-grill` 的 description 補上 `mreq-apply` 的交接.

## 0.18.0

### Changed

- `mreq-close` 讓使用者挑選文件時, 每個選項的 label 開頭用方括號標示文件的 status, 例: `[done] add login retry`. `done` 的文件排前面, 其他文件依 `list` 順序排在後面.

## 0.17.0

### Changed

- `mreq-grill` 確認重述的選項改為: "Correct, write it into the document, then implement" (推薦), "stop here", "then keep grilling", "Something is wrong". "then keep grilling" 取代 "Grill more": 先把已確認的結論寫回文件, 再自動開始下一輪, 不需要重新執行 `/mreq-grill`. 要繼續 grill, 一定先寫回, 所以已確認的結論不會只留在對話裡. Discuss only 不寫回文件, 選項是 "Correct, stop here", "Correct, keep grilling" 與 "Something is wrong".
- `mreq-grill` 每次重述都包含文件還沒有的全部內容. 寫回之後, 只重述之後各輪的變更. 還沒寫回時 (例: 選了 "Something is wrong" 之後), 仍然完整重述. 所以選 "Correct" 只確認最後一次重述, 寫回的內容就是那一次重述.
- 同一個對話再 grill 同一個對象時, 只做差異 (`mreq-shared/GRILL.md` 的 "A later round"). 只掃上一輪改變的項目, 仍未決的項目與使用者指定的焦點. 已成立的主張與已確認的前提不重新驗證. 只回報有新發現的象限. `mreq-define` 的 "先 grill, 不寫文件" 適用同樣的規則. 使用者要求時仍然做完整的掃描; 新的對話一律從完整的掃描開始.
- `mreq-grill` 在同一個對話再次處理同一份文件時, 重讀文件, 但只重讀有變更的程式碼.

## 0.16.0

### Changed

- `mreq-define` 確認重述的那一題同時選下一步, 寫完文件後不再問 "Implement / Pressure-test / Stop here". 一般需求的選項: "Correct, write the document, then implement" (推薦), "then grill it", "write the document only", "Something is wrong". 計畫還沒被檢驗時, 推薦 "then grill it". 選項沒有的下一步在文字欄輸入.
- `mreq-define` 遇到小需求 (Simple 而且沒有延後的決策) 時, 推薦 "Correct, implement now, no document". 選項順序: "implement now, no document", "grill it first, no document", "write the document, then implement", "Something is wrong".
- `mreq-define` 在使用者明確要求跳過確認時, 寫完文件就給出路徑並停止, 不再問下一步.
- `mreq-grill` 確認重述的那一題同時選下一步, 寫回文件後不再詢問. 選項: "Correct, write it into the document, then implement" (推薦), "stop here", "Grill more", "Something is wrong". "Grill more" 在寫回文件之前繼續 grill.
- `mreq-close` 沒有指定路徑時, 如果只有一份 `done` 的文件, 而且沒有 `warning` 或 `error`, 直接核對那一份, 不再詢問.
- `mreq-close` 找不到測試指令 (文件, README 與 agent 指示檔都沒有) 時不再詢問 "Close anyway / Keep it", 只在報告寫出沒有執行測試. 這不算通過. 指令被拒絕時仍然詢問.
- `mreq-close` 交給 `mreq-apply` 前, 不再提醒修正並 commit 後再執行 `/mreq-close`. 選了 Stop 或 Keep it 時, 只給出 `/mreq-apply <path>` 與要修的項目.
- `mreq-apply` 的進度兩行每次執行只顯示一次. 使用者回答問題後繼續工作的回合, 不再執行 `progress`.
- `mreq-how` 與 `mreq-graph` 的報告不再詢問 "Open it / Don't open", 只給出頁面路徑. 使用者要求時才開啟頁面.
- `mreq-define`, `mreq-grill`, `mreq-how`, `mreq-graph` 確認時, 不再提示可以在文字欄輸入修正. 在文字欄輸入的修正仍然照常處理.
- `mreq-define` 只寫文件後停止時, 只給出文件路徑. 不寫文件的報告, 不再說明沒有文件可以 close.

## 0.15.1

### Changed

- `mreq-apply` 完成所有 task 後, 只提示 `/mreq-close <path>`, 不再提醒先 commit.

## 0.15.0

### Changed

- `mreq-apply` 沒有指定文件時, 如果 `list --open` 只有一份文件, 而且沒有 `warning` 或 `error`, 直接實作那份文件, 不再詢問. 文件路徑由 `progress` 的 `Using:` 行顯示.
- `mreq-grill` 沒有指定文件時, 適用同樣的規則: 只有一份開啟中的文件時直接 grill, 不再詢問. 開始前先說明文件的標題與絕對路徑.

## 0.14.1

### Changed

- `mreq-apply` 與 `mreq-close` 找不到文件時, 說明後停止. `mreq-apply` 建議用 `/mreq-define` 開始新工作.
- `mreq-grill` 選了 Discuss only 之後, "Correct, stop here" 直接給出文件路徑並停止, 不再問下一步.
- `mreq-close` 測試失敗時, 多一個 "Close anyway" 選項. 測試失敗, 測試沒執行與 finding 的問題一起問, 測試的問題排前面. 選了 Stop 或 Keep it 之後, 不再問剩下的問題. 依序處理答案: 任一 Stop 或 Keep it 就停止; 否則任一 Fix 就交給 `mreq-apply`; 否則刪除文件. 失敗的測試只在選了 Fix now 時才交給 `mreq-apply`.
- 流程頁補上漏畫的詢問點: `mreq-define` 的 "Continue it" 與 "Explain it", `mreq-grill` 象限 2 與 3 的提問, `mreq-how` 對未知 `--xxx` 的讀者詢問.

## 0.14.0

### Changed

- `mreq-close` 不再要求, 也不再建議新的 session. 同一個 session 做過修改時, 不再詢問 "Continue here" 或 "Stop", 直接核對. `mreq-apply` 與 `mreq-close` 提示 `/mreq-close` 時, 不再建議新的 session. 核對仍然只依照現在讀到的文件與程式碼, 不依照對話記憶.

## 0.13.0

### Added

- `mreq-define` 新增不寫文件的流程. 需求是 Simple 而且沒有延後的決策時, 確認重述的第二個與第三個選項換成 "Correct, implement now, no document" 與 "Correct, grill it first, no document". 選了直接實作之後, 在同一個 session 實作, 結束時對照重述回報, 不需要 `/mreq-close`. 選了先 grill 之後, `mreq-define` 自己對重述做四象限 grill, 不寫檔案, 然後再重述一次. 使用者也可以在文字欄要求不寫文件; 這時不看需求大小. 工作超出重述的範圍或中途停止時, 會補寫文件, 之後用 `mreq-apply` 接續.

### Changed

- grill 的方法 (四象限, 訪談規則, 限制) 移到 `mreq-shared/GRILL.md`. `mreq-grill` 與 `mreq-define` 都讀這一份. 只安裝部分 skill 時, 必須同時更新 `mreq-shared`.

## 0.12.0

### Added

- `mreq-define` 確認重述時, 多一個 "Correct, write the document, then implement" 選項. 選了之後, 寫完文件就直接接 `mreq-apply`, 不再多問一次下一步.
- `tests/`: `mreq.py` 與 `page.py` 的單元測試, 各 SKILL.md 共用段落的一致性檢查, 版本號檢查. 執行 `python -m unittest discover -s tests`.

### Changed

- `mreq-how` 與 `mreq-graph` 共用 `mreq-shared/scripts/page.py`. 第一個參數是 `how` 或 `graph`, 例如 `page.py how new <slug>`. 各 skill 目錄下的 `page.py` 已移除. 只安裝部分 skill 時, 必須同時更新 `mreq-shared`.
- 每個 skill 都用 `uv run "${CLAUDE_SKILL_DIR}/../mreq-shared/scripts/<script>"` 執行 script. script 的路徑一律加雙引號. 所有路徑都用 `/`, Windows 也一樣.
- `mreq-apply`: 文件是 `done`, task 全部勾選, 而且沒有 findings 時, 說明已完成並給出 `/mreq-close <path>`, 然後停止. `done` 但還有未勾選的 task 時, 先設回 `active` 再繼續.
- `mreq-close`: "Tests not rerun" 改名為 "Tests already run by a task", 避免和 "Tests not run" 混淆.
- `page.py` 移除沒有 skill 使用的 `dir` 指令.

### Fixed

- `page.py` 在 Windows 印出的路徑改用 `/`. 原本的反斜線路徑沒加引號貼進 Git Bash 時, 反斜線會消失.
- `page.py` 的錯誤訊息改指向 `MERMAID.md`. figure 與顏色的規則在那裡, 不在 `WRITING.md`.
- `mreq-grill`: 補上 `update` 之後要再讀一次文件, 和 `mreq-apply` 相同.
- `plugin.json` 補上 description, 並修正 keywords.

## 0.11.1

### Added

- 輸入 slash command 時顯示參數提示 (`argument-hint`): `/mreq-how [--plain] <question>`, `/mreq-define <request>`, `/mreq-graph <description>`, `/mreq-apply`, `/mreq-grill`, `/mreq-close` 顯示 `[<path>]`.

## 0.11.0

### Added

- `mreq-how` 新增 `--plain` style: `/mreq-how --plain <問題>`. 頁面寫給企劃, PM 等不讀程式碼的人: 用功能名詞解說, 列出規則與數值, 不放路徑, `path:line` 和程式碼名稱. 內容仍然逐一對照程式碼確認. 沒加 style 時維持原本的工程師版. 不認得的 `--` 參數會用選項詢問讀者是誰.

## 0.10.0

### Changed

- `mreq-close` 不再重跑 `mreq-apply` 已跑過的測試指令. 條件: 有已勾選的 task, 而且它的工作就是跑相關測試 (例: `issue` 的 "Run the related tests"). 只說明檢查方式的 task, 或未勾選的 task, 不算. repro, Behavior Pin 與 task 自己的檢查仍會執行. 報告會寫出沒重跑的指令與 task 編號.

## 0.9.0

### Changed

- 每個 skill 都用 `AskUserQuestion` 的選項提問: 每題 2 到 4 個選項, 推薦答案排第一. 選文件, 確認解讀, 是否開啟網頁, build 失敗後的處理, 都改成選項. 選項沒有的答案, 在選項下方的文字欄輸入.
- `mreq-define` 與 `mreq-grill` 確認重述時, 多一個 "Something is wrong" 選項, 用多選標出有誤的項目. 訪談可以選 "Decide later" 或 "Leave it open".
- skill 之間改用 Skill tool 直接接續, 不需要輸入指令: `mreq-define` 繼續舊文件時接 `mreq-apply`; `mreq-apply` 選 "Grill first" 時接 `mreq-grill`; `mreq-close` 發現未完成的 task, 測試失敗或選 "Fix the code" 時, 帶 findings 接 `mreq-apply`, 而且不刪除文件.
- 「只有使用者」能呼叫的 skill (`mreq-define`, `mreq-close`, `mreq-how`, `mreq-graph`) 仍要手動輸入. skill 會給出填好參數的完整指令.

## 0.8.0

### Breaking

- `mreq-do` 改名為 `mreq-define`. 請改用 `/mreq-define <需求>`. 舊名稱 `do` 容易被理解成"直接實作", 但這個 skill 只負責定義需求並產生任務文件.
