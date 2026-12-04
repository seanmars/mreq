# AGENTS

## 更新版本

版本號寫在 3 個地方, 必須相同: `plugin.json` 的 `version`, `.claude-plugin/marketplace.json` 的 `plugins[0].version`, 與 `CHANGELOG.md` 最上面的版本標題. `tests/test_versions.py` 會檢查.

用 `tools/bump.py` 更新版本. 不要手動修改這 3 個檔案.

1. 決定版本號. 使用者有指定時, 使用它. 沒有指定時, 升 minor.
2. 執行 script:
   - `python tools/bump.py`: 升 minor, patch 歸零 (例: `0.26.3` → `0.27.0`).
   - `python tools/bump.py X.Y.Z`: 使用指定的版本號. 它必須大於目前的版本號.
3. 讀 script 的結果:
   - 成功 (exit code 0): 它印出 `<舊版本> -> <新版本>`, 並在 3 個檔案各修改 1 行. `CHANGELOG.md` 的 `## Unreleased` 變成 `## X.Y.Z`. 不要新增空的 `## Unreleased`.
   - 失敗 (exit code 1): 它印出原因, 而且不修改任何檔案. 停止, 並告訴使用者原因. 不要改用手動修改. 例: `CHANGELOG.md` 沒有 `## Unreleased` 時, 沒有可以發布的內容.
4. 執行 `python -m unittest discover -s tests`. 全部通過才算完成.
5. 回報舊版本號與新版本號.

使用者要求時才 commit 或建立 tag:

- commit 訊息: `chore(release): bump version to X.Y.Z`. 這個 commit 只包含上面 3 個檔案.
- tag: `vX.Y.Z`, 指向這個 commit.
