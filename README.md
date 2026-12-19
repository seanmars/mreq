# mreq

## Skill

| Skill | 作用 | 誰能呼叫 |
|---|---|---|
| `mreq-define` | 判斷意圖 (feature / issue / refactor / task),訪談,確認後產生文件. 推薦的答案與 task 遵守 2 條設計準則: 不過度設計, 不重造輪子. 小需求可以不寫文件, 直接實作. 沒有給需求, 而且對話裡有 `mreq-pro` 或 `mreq-terms` 的結果時, 直接使用最新那一個結果給的 prompt 與答案 | 只有使用者 |
| `mreq-grill` | 用四象限壓力測試文件,把結論寫回文件 | 使用者, agent |
| `mreq-apply` | 逐項實作文件的 Tasks,更新 checkbox 和 Handoff. 實作遵守同樣的 2 條設計準則. 加 `--orch` 改用 orchestrate 模式: 每個 phase 由一個 subagent 實作, 再由另一個 subagent 驗證. `/mreq-setting orch --on` 之後不需要加 | 使用者, agent |
| `mreq-close` | 核對程式碼與文件,通過後刪除文件 | 只有使用者 |
| `mreq-setting` | 顯示或修改這個專案的 mreq 設定, 存在 `.mreq/settings.json` (個人設定, 不進版控). 目前只有 `orch`: `/mreq-setting orch --on` 讓 `mreq-apply` 預設使用 orchestrate 模式, `--off` 關閉, 不加 flag 只顯示 | 只有使用者 |
| `mreq-how` | 先確認問題的解讀,再產生解說程式碼的離線 HTML,附 Mermaid 圖表與圖例,放在 session root 的 `.mreq/how/`. 預設寫給用功能認識產品的讀者 (企劃, PM): 用功能名詞, 不放程式碼位置. 加 `--detail` 輸出更多資訊, 寫給要修改程式碼的工程師: 引用 `path:line`, 用程式碼裡的名稱, 並附檔案位置 | 只有使用者 |
| `mreq-graph` | 先確認描述的解讀,再把描述畫成 Mermaid 圖表,產生附圖例的離線 HTML,放在 session root 的 `.mreq/graph/` | 只有使用者 |
| `mreq-govern` | 長時間自主重構整個 codebase, 降低架構的 entropy. 先在 `docs/architecture/` 寫出架構地圖, 依賴, entropy 清單, baseline 與評分的 task 清單, 再一次做一個 task: 合併重複實作, 解除耦合, 用自動檢查鎖住邊界. 在專用的 branch 工作 (預設在獨立的 worktree), 每個 commit 都不能有 `BASELINE.md` 沒有列出的失敗 (build, type check, lint, 全部測試), 不 push. 產品決策或破壞相容的修改不實作, 寫進 `PENDING_DECISIONS.md`. 開始時會問是否搭配 `/goal`: 選擇搭配時, 它給出可複製的 `/goal` 指令, 然後停止; 輸入指令後, 會一直執行到 `/goal` 的條件成立. 單一範圍的重構請用 `mreq-define` | 只有使用者 |
| `mreq-pro` | 改寫 prompt, 要求頂尖專家的做法: 更深, 不是更大. 先回答關鍵難點, 原始資料, 方法與工具, 外部驗證, 再給出可複製的新 prompt. 沒有給 prompt 時, 改寫最近一次的需求; 對話裡有 `mreq-terms` 的結果時, 改寫它給的 prompt. 接著輸入 `/mreq-define` (不給需求), 就會用這個新 prompt 開始工作 | 只有使用者 |
| `mreq-terms` | 使用者有想法, 但缺少專家的術語與知識時使用. 依照 prompt, 對話與檔案, 給出 5 到 12 個適合的術語 (意思, 專家知道的事, 已打開確認的連結), 看起來對但不適合的術語, 2 到 3 個相鄰領域, 使用者沒提到的事, 再用術語改寫 prompt. 沒有給 prompt 時, 使用最近一次的需求. 接著輸入 `/mreq-pro` (不給 prompt), 就會加深這個新 prompt; 輸入 `/mreq-define` (不給需求), 就會用它開始工作 | 只有使用者 |
| `mreq-deepdefine` | 對同一個需求依序執行 `mreq-terms`, `mreq-pro`, `mreq-define`, 只需要輸入 1 個指令. 階段之間不停頓: 先輸出術語, 再輸出加深的 prompt, 然後開始 `mreq-define` 的訪談. 這 3 個 skill 都要安裝 | 只有使用者 |
| `mreq-testguard` | 寫測試或測試失敗時, 禁止為了綠燈而刪除, 跳過或弱化測試, 也禁止為了測試扭曲程式碼 (例: 在程式碼判斷測試環境). 開始前記錄已經失敗的測試, 這些測試只回報, 不修改. 新測試必須證明能抓到 bug. 誰對由規格決定: 要改既有的測試時, 先附上舊斷言, 新斷言與規格的出處, 再問使用者. 完成前執行 `testguard.py check` 檢查 git diff, 每個 finding 都要還原或寫出理由. 無法誠實變綠時, 回報紅燈. 它不讀寫 `.mreq/` | 使用者, agent |
| `mreq-tdd` | 用 test-first 的方式修 bug: 先寫最小的失敗測試, 確認它因為 bug 的原因失敗, 再修正原因, 然後確認它通過. 測試的成本太高時, 改用最接近的可執行檢查. 它讀 `mreq-testguard` 並遵守測試的規則. `mreq-apply` 修 bug 時會讀它. 改寫自 [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的 `tdd` (MIT) | 只有使用者 (`mreq-apply` 修 bug 時讀它的檔案) |
| `receiving-code-review` | 收到 code review 的意見時, 先對照 codebase 驗證每一項, 再逐項實作與測試. 意見不清楚時先問; 意見錯誤時, 用技術理由反駁. 不使用客套的同意或感謝. 它是附帶的工具, 不屬於 mreq 流程: 它不讀寫 `.mreq/`. 內容來自 [obra/superpowers](https://github.com/obra/superpowers) (MIT), 授權聲明在 skill 目錄的 `LICENSE` | 使用者, agent |

「誰能呼叫」由各 agent 自己的設定控制. Claude Code, Grok 與 Antigravity 讀 SKILL.md 的 `disable-model-invocation`. Codex 讀各 skill 的 `agents/openai.yaml` (`allow_implicit_invocation: false`). 其他 agent 可能兩者都不讀, 模型可能自動觸發任何一個 skill. `mreq-close` 核對通過後會直接刪除文件.

典型流程: `/mreq-define` → (`mreq-grill`) → `mreq-apply` → commit (程式碼和 `.mreq/`) → `/mreq-close`.

小需求流程: `/mreq-define` → 確認重述時選「直接實作, 不寫文件」(小需求的推薦選項) → 在同一個 session 實作 → 對照重述回報. 這個流程不產生文件, 也不需要 `/mreq-close`. 實作前也可以選「先 grill, 不寫文件」: `mreq-define` 自己 grill 重述, 然後再重述一次. 需求是 Simple 而且沒有延後的決策時, `mreq-define` 才提供這個選項; 你也可以在文字欄直接要求不寫文件. 工作超出重述的範圍或中途停止時, `mreq-define` 會補寫文件, 之後用 `mreq-apply` 接續.

先加深需求的流程: (`/mreq-terms`) → `/mreq-pro` → `/mreq-define` (不給需求). `mreq-define` 直接使用 `mreq-pro` 的結果: 新 prompt 就是需求, 四題不重新回答. `mreq-pro` 留給你的問題在訪談時問. 它指名的方法, 工具與 pass/fail 條件原樣寫進重述; 它刪除或縮小的部分寫進 Out of scope. `mreq-pro` 不一定讀過程式碼, 所以它的答案與程式碼衝突時, 以程式碼為準, 並在重述時說明.

也可以跳過 `/mreq-pro`: `/mreq-terms` → `/mreq-define` (不給需求). 這時術語原樣寫進重述, `mreq-terms` 列出的 "沒提到的事" 在訪談時問. prompt 可能是不只一個問題時, `mreq-terms` 選定的那一個寫進 Assumptions, 除非你已經確認. 它說不適合的術語不會出現在文件裡.

對話裡兩個結果都有時, `mreq-define` 使用最新的那一個. 你給了其他需求時, `mreq-define` 使用你給的需求.

一個指令完成上面 3 步: `/mreq-deepdefine <request>`. 它依序執行 `mreq-terms`, `mreq-pro`, `mreq-define`, 階段之間不停頓, 也不問是否繼續. 你回答的第一個問題來自 `mreq-define`. 這時 `mreq-define` 同時使用兩個結果: `mreq-pro` 的結果, 與 `mreq-terms` 的結果. 要在階段之間修改 prompt 時, 請分開輸入 3 個指令.

skill 之間能自動接續的地方, 不需要輸入指令. `mreq-define` 與 `mreq-grill` 確認重述的那一題同時選下一步, 寫完文件後不再多問一次: `mreq-define` 可接 `mreq-grill` 或 `mreq-apply`, `mreq-grill` 與 `mreq-apply` 可互相接續, `mreq-close` 發現未完成的 task, 失敗的測試或要修正的 finding 時, 可帶著它們接 `mreq-apply`. `mreq-grill` 確認時也可以選「寫回後繼續 grill」: 已確認的結論先寫回文件, 然後直接開始下一輪. 同一個對話的下一輪只 grill 有變更的項目, 仍未決的項目與你指定的焦點. 第一輪也可以指定焦點, 例: `/mreq-grill <path> 錯誤處理`: 四象限仍然全部掃描, 但焦點的部分問得更深, 並先回報. 「只有使用者」能呼叫的 skill 不會被自動接續, 這時 skill 會給出完整的指令讓你執行.

agent 有選項提問的 tool 時, 每個問題都用選項回答: Claude Code 的 `AskUserQuestion`, Grok 的 `ask_user_question`, Antigravity 的 `ask_question`, Codex 的 `request_user_input` (只在 Plan mode). 選項沒有你要的答案時, 在選項下方的文字欄輸入. 沒有這種 tool 時, skill 用編號清單提問.

orchestrate 模式: `/mreq-apply [<path>] --orch`. 也可以在對話裡用自己的話要求, 例: "用 orch mode", "用 orchestrator", "交給 subagent 做". 這些字只出現在文件, findings 或工作的主題時, 不會開啟; 無法判斷時也不開啟. 開啟時, 進度訊息會說明; Claude Code 目前不會顯示這則訊息, 畫面只有一行摘要. 主 agent 只管理文件, 不讀程式碼. 每個 phase 派一個 subagent 實作, 再派另一個 subagent 驗證; 驗證通過後, 主 agent 才把這個 phase 的 task 打勾. phase 是 `## Tasks` 裡一個 `### ` 標題底下的 task; 沒有標題時, 全部 task 是一個 phase. task 可以分成能各自檢查的階段時, `mreq-define` 會寫出這些標題. 驗證的 subagent 不會拿到實作的 subagent 的結論. 同一個 phase 驗證失敗兩次時, 主 agent 會問你. 驗證的 subagent 無法執行某個檢查時 (例: 檢查需要修改之前的程式碼), 主 agent 也會問你: 由它自己實作這個 phase, 接受閱讀的結論, 或停止. 這個模式使用的 token 比較多, 適合 task 多的文件. agent 不能 spawn 可以寫入檔案的 subagent 時, `mreq-apply` 改用一般模式.

要讓 orchestrate 模式成為預設: `/mreq-setting orch --on`. 設定寫在專案的 `.mreq/settings.json`, 所以每個 agent 都讀同一份. 它是個人設定, 不進版控: 寫入時, `mreq.py` 會在 `.mreq/.gitignore` 加上 `settings.json` 這一行 (檔案不存在時建立它, 已經有的內容保留). 之後 `/mreq-apply` 不加 `--orch` 也使用這個模式, 其他 skill 自動接續 `mreq-apply` 時也是. 進度訊息會多一行 `Orchestrate: on`. 單次不使用: `/mreq-apply [<path>] --no-orch`, 或在對話裡說明. 關閉預設: `/mreq-setting orch --off`. 只看目前的值: `/mreq-setting orch`. 設定檔無法讀取時, `mreq-apply` 把設定當作 off, 並顯示 `Warning:`.

`mreq-apply` 不會自己 commit. `mreq-close` 刪除前不檢查 git 狀態, 也不詢問. 沒有指定路徑, 而且只有一份 `done` 的文件時, `/mreq-close` 直接核對那一份. 要保留文件內容, 請先 commit, 再執行 `/mreq-close`.

`/mreq-close` 可以在任何 session 執行, 包括做修改的同一個 session. 它只依照現在讀到的文件與程式碼判斷, 不依照對話記憶.

## 安裝

每個 skill 都帶著自己需要的檔案, 所以可以只安裝部分 skill. 下面兩種方式選一種, 不要同時使用.

### Claude Code plugin

```sh
claude plugin marketplace add seanmars/mreq
claude plugin install mreq@mreq
```

plugin 一定會安裝全部 skill. skill 名稱前會加上 `mreq:`, 例如 `/mreq:mreq-define`. 沒有其他同名指令時, `/mreq-define` 也能用.

### 其他 agent

使用 [vercel-labs/skills](https://github.com/vercel-labs/skills) CLI 安裝. `--skill '*'` 選擇全部 skill, `-a` 選擇 agent.

```sh
npx skills add seanmars/mreq --skill '*' -a codex
```

| Agent | `-a` | 安裝位置 (project) | 呼叫方式 |
|---|---|---|---|
| Codex | `codex` | `.agents/skills/` | `$mreq-define <request>`, 或 `/skills` 選擇 |
| Grok Build | `grok` | `.grok/skills/` | `/mreq-define <request>` |
| Antigravity | `antigravity` | `.agents/skills/` | `/mreq-define <request>` |

- 只安裝部分 skill 時, 自動接續只能接到已安裝的 skill. 例: `mreq-define` 接 `mreq-apply`, 兩個都要安裝.
- 請安裝在 project, 不要加 `-g`. Codex 與 Antigravity 的 sandbox 可能讀不到 home 目錄下的 skill.
- 已經用 plugin 安裝時, 不要再用 `-a claude-code` 安裝. Claude Code 會同時載入兩份.
- sandbox 封鎖 `uv` 時 (沒有網路, 或 uv cache 不可寫入), skill 會改用 `python`. 同一個對話只會失敗一次.

## 需求

`uv`, 或 Python 3.10 以上. script 只用標準函式庫.

安裝時需要 Node.js (`npx`). 使用 skill 時不需要. `mreq-how` 與 `mreq-graph` 有 Node.js 時會在 build 時檢查每張圖; 沒有時仍會產生頁面, 但不檢查.

## 目錄結構

```
.claude-plugin/
└── marketplace.json  # Claude Code plugin marketplace, plugin 為整個 repo
skills/           # 只限使用者呼叫的 skill 另有 agents/openai.yaml (Codex)
├── mreq-define/  # SKILL.md, EXPLORER.md, templates/, 複本: scripts/mreq.py, GRILL.md
├── mreq-grill/   # 複本: scripts/mreq.py, GRILL.md
├── mreq-apply/   # SKILL.md, ORCHESTRATOR.md, IMPLEMENTER.md, VERIFIER.md, DESIGN.md, 複本: scripts/mreq.py
├── mreq-close/   # 複本: scripts/mreq.py
├── mreq-setting/ # 複本: scripts/mreq.py
├── mreq-how/     # SKILL.md, EXPLORER.md, WRITING.md, skeleton.html, 複本: scripts/page.py, scripts/check.mjs, vendor/ (Pele), MERMAID.md
├── mreq-graph/   # SKILL.md, WRITING.md, skeleton.html, 複本同 mreq-how
├── mreq-pro/
├── mreq-govern/
├── mreq-terms/
├── mreq-deepdefine/  # 讀 mreq-terms, mreq-pro, mreq-define 的 SKILL.md 並依序執行
├── mreq-testguard/   # 複本: scripts/testguard.py
├── mreq-tdd/         # 載入 mreq-testguard; 改寫自 pstack 的 tdd (MIT)
└── receiving-code-review/  # 來自 obra/superpowers, 附上游的 LICENSE (MIT)
shared/           # 複本的來源, 不是 skill: scripts/, vendor/, GRILL.md, MERMAID.md
tools/
├── bump.py       # 更新 3 個檔案的版本號: python tools/bump.py [<X.Y.Z>], 不給版本號時升 minor
├── sync.py       # 把 shared/ 的檔案複製到使用它的 skill
└── tokens.py     # 列出每個 skill 的 token 估計量: uv run tools/tokens.py [--files]
tests/            # python -m unittest discover -s tests
```

多個 skill 使用的檔案只在 `shared/` 修改. 修改後執行 `python tools/sync.py`. 不要直接修改 skill 裡的複本: 複本與 `shared/` 不同時, 測試會失敗.