# 檔案備份與同步工具

一個輕量級的 Python 檔案備份與同步解決方案，支援增量備份、智慧型檔案篩選和完整性驗證。

## 專案結構

```
copy/
├── common.py           # 共用函式模組
├── copy.py            # 增量備份工具
├── sync.py            # 檔案同步工具
├── config.json        # 設定檔
└── README.md          # 說明文件
```

## 功能特色

### 🔄 copy.py - 增量備份工具

- **增量備份**：只複製新增或修改過的檔案，節省時間與空間
- **智慧型忽略規則**：
  - 根目錄鎖定模式：`/folder` 只忽略來源根目錄下的特定路徑
  - 全域比對模式：`*.tmp` 或 `node_modules` 會忽略所有符合的檔案/資料夾
- **完整性驗證**：使用 SHA-256 hash 確保複製後的檔案正確無誤
- **效能優化**：
  - 動態修剪目錄樹，避免掃描不必要的資料夾
  - 可設定檔案大小閾值，大檔案跳過 hash 驗證以加快速度
- **進度顯示**：即時顯示處理進度（已處理/總數、百分比）
- **預覽模式**：dry-run 模式可在實際執行前預覽將要複製的檔案
- **命令列參數**：豐富的命令列選項，靈活控制備份行為
- **備份日誌**：可將備份記錄儲存到日誌檔案，方便追蹤
- **詳細報告**：顯示已複製、已跳過、已忽略和錯誤檔案的統計資訊

### 🗑️ sync.py - 檔案同步工具

- **安全同步**：將已刪除的檔案移至 `.trash` 資料夾，而非直接刪除
- **批量處理**：同時處理檔案和目錄
- **預覽模式**：dry-run 模式可在實際執行前預覽將要處理的檔案
- **智慧型忽略**：與 copy.py 共用相同的忽略規則
- **詳細日誌**：記錄所有操作和錯誤詳情
- **錯誤處理**：自動處理權限不足、檔案鎖定等常見錯誤

## 系統需求

- Python 3.8 或以上版本
- 標準函式庫（無需額外安裝套件）

---

## 打包成 EXE 執行檔

本工具可以打包成 Windows 可執行檔（.exe），讓沒有安裝 Python 的電腦也能使用。

### 快速打包

使用 PyInstaller 打包成單一執行檔：

```bash
# 安裝 PyInstaller
pip install pyinstaller

# 打包備份工具
pyinstaller --onefile --name backup-tool copy.py

# 打包同步工具
pyinstaller --onefile --name sync-tool sync.py

# 執行檔位於 dist 資料夾
cd dist
backup-tool.exe --dry-run
sync-tool.exe --dry-run
```

### 詳細打包指南

完整的打包操作步驟、參數說明、批次檔建立、常見問題等，請參閱：

📖 **[PACKAGING_GUIDE.md](PACKAGING_GUIDE.md)** - PyInstaller 打包 EXE 詳細操作指南

指南包含：
- 📋 逐步打包教學
- 🔧 所有參數詳細說明
- 🛠️ 建立便利的批次檔範本
- 📦 完整的自動化打包腳本
- ❓ 常見問題與解決方法
- 🎓 進階技巧（自訂圖示、版本資訊等）

---

## 快速開始

### 1. 設定 config.json

```json
{
  "source_dir": "E:",
  "backup_dir": "F:\\虛擬機備份",
  "trash_dir": "F:\\虛擬機備份\\.trash",
  "ignore_list": [
    "$RECYCLE.BIN",
    "System Volume Information",
    "/Program Files",
    "/Program Files (x86)",
    "/Windows",
    "node_modules",
    "__pycache__",
    ".git",
    "*.tmp",
    "*.log",
    "/.trash"
  ],
  "verify_size_limit_mb": 100
}
```

### 2. 執行備份

```bash
# 備份新增/修改的檔案
python copy.py

# 預覽要同步刪除的檔案
python sync.py --dry-run

# 執行同步（移至 trash）
python sync.py
```

### 3. 建議工作流程

```bash
# 1. 備份新增/修改的檔案
python copy.py --log backup.log

# 2. 預覽要同步刪除的檔案
python sync.py --dry-run --verbose

# 3. 確認無誤後執行同步
python sync.py --log sync.log

# 4. 定期清理 trash 資料夾
# 手動檢查並刪除 trash 資料夾
```

---

## copy.py - 增量備份工具

### 使用方法

**基本使用**：
```bash
python copy.py
```

**使用命令列參數**：
```bash
# 預覽模式 - 不實際複製，只顯示將要執行的操作
python copy.py --dry-run

# 詳細輸出模式 - 顯示更多訊息
python copy.py --verbose

# 跳過所有 Hash 驗證（加快速度）
python copy.py --no-verify

# 只驗證小於 500 MB 的檔案
python copy.py --verify-limit 500

# 使用自訂設定檔
python copy.py --config my_backup.json

# 儲存日誌到檔案
python copy.py --log backup.log

# 組合使用多個參數
python copy.py --verbose --verify-limit 200 --log backup.log
```

**查看所有參數說明**：
```bash
python copy.py --help
```

### 命令列參數

| 參數 | 縮寫 | 說明 |
|------|------|------|
| `--dry-run` | - | 預覽模式，顯示將要執行的操作但不實際複製檔案 |
| `--verbose` | `-v` | 詳細輸出模式，顯示更多訊息（包含跳過的檔案） |
| `--no-verify` | - | 跳過所有檔案的 Hash 驗證（加快速度但不檢查完整性） |
| `--verify-limit MB` | - | Hash 驗證的檔案大小上限 (MB)，超過此大小的檔案將跳過驗證 |
| `--config FILE` | `-c` | 指定設定檔路徑（預設：config.json） |
| `--log FILE` | `-l` | 儲存日誌到指定檔案 |
| `--help` | `-h` | 顯示說明訊息 |

### 使用案例

#### 案例 1：首次備份大型磁碟
```bash
# 1. 先預覽要備份的內容
python copy.py --dry-run

# 2. 確認無誤後執行，並儲存日誌
python copy.py --log backup_20250101.log
```

#### 案例 2：快速備份（跳過大檔案驗證）
```bash
# 只驗證小於 50 MB 的檔案，加快大型備份速度
python copy.py --verify-limit 50 --verbose
```

#### 案例 3：本機硬碟間快速複製
```bash
# 本機硬碟間複製可信任，完全跳過驗證以獲得最快速度
python copy.py --no-verify
```

#### 案例 4：多組設定檔管理不同備份任務
```bash
# 文件備份
python copy.py --config documents.json --log logs/documents.log

# 專案備份
python copy.py --config projects.json --log logs/projects.log

# 照片備份
python copy.py --config photos.json --log logs/photos.log
```

---

## sync.py - 檔案同步工具

### 使用方法

**基本使用**：

```bash
# 預覽模式 - 查看將要處理的檔案（強烈建議先執行）
python sync.py --dry-run

# 執行同步 - 移動到 trash 資料夾
python sync.py

# 直接刪除（危險！）
python sync.py --delete
```

**進階用法**：

```bash
# 詳細輸出模式
python sync.py --verbose --dry-run

# 儲存日誌到檔案
python sync.py --log sync.log

# 使用自訂設定檔
python sync.py --config custom.json

# 組合使用
python sync.py --verbose --log sync_$(date +%Y%m%d).log
```

### 命令列參數

| 參數 | 縮寫 | 說明 |
|------|------|------|
| `--dry-run` | - | 預覽模式，顯示將要執行的操作但不實際執行 |
| `--delete` | - | 直接刪除檔案而非移至 trash（危險！建議先用 --dry-run） |
| `--verbose` | `-v` | 詳細輸出模式，顯示更多訊息 |
| `--config FILE` | `-c` | 指定設定檔路徑（預設：config.json） |
| `--log FILE` | `-l` | 儲存日誌到指定檔案 |
| `--help` | `-h` | 顯示說明訊息 |

### 使用案例

#### 案例 1：首次使用（安全模式）

```bash
# 1. 先預覽要處理的檔案
python sync.py --dry-run

# 2. 確認無誤後執行，並儲存日誌
python sync.py --log sync_20250101.log

# 3. 檢查 trash 資料夾，確認沒有誤刪
# 4. 確認無誤後手動刪除 trash 資料夾
```

#### 案例 2：定期同步

```bash
# 每次備份後執行同步
python copy.py --log backup.log
python sync.py --log sync.log

# 檢查日誌確認無誤
cat sync.log
```

#### 案例 3：直接刪除模式（高風險）

```bash
# 1. 先預覽
python sync.py --delete --dry-run

# 2. 再次確認
python sync.py --delete --dry-run --verbose

# 3. 執行刪除（不可逆！）
python sync.py --delete
```

### ⚠️ 重要警告

- **務必先使用 `--dry-run`**：第一次執行前必須預覽，確認不會誤刪重要檔案
- **trash 資料夾是安全網**：預設會移至 trash 而非直接刪除，確認無誤後再手動清理
- **`--delete` 模式不可逆**：直接刪除的檔案無法復原，使用前務必三思
- **定期檢查 trash**：避免 trash 資料夾佔用過多空間

---

## config.json 設定說明

### 完整範例

**Windows 範例**：
```json
{
  "source_dir": "D:",
  "backup_dir": "E:/Backup",
  "trash_dir": "E:/Backup/.trash",
  "ignore_list": [
    "/Program Files",
    "/Program Files (x86)",
    "/Windows",
    "*.tmp",
    "*.log",
    "/.trash"
  ],
  "verify_size_limit_mb": 100
}
```

**macOS/Linux 範例**：
```json
{
  "source_dir": "/Users/username/Documents",
  "backup_dir": "/Volumes/External/Backup",
  "trash_dir": "/Volumes/External/Backup/.trash",
  "ignore_list": [
    "node_modules",
    ".git",
    ".DS_Store",
    "*.cache",
    "/.trash"
  ],
  "verify_size_limit_mb": 100
}
```

### 設定項目說明

#### source_dir
來源目錄路徑。

- Windows：可使用 `D:` 或 `D:\`（程式會自動處理）
- macOS/Linux：使用絕對路徑，如 `/Users/username/Documents`

#### backup_dir
備份目標目錄路徑，會保持來源的目錄結構。

#### trash_dir
trash 資料夾路徑，用於存放已刪除的檔案。

- 預設值：`{backup_dir}/.trash`
- 建議將 `/.trash` 加入 `ignore_list`，避免備份 trash 資料夾

#### verify_size_limit_mb
Hash 驗證的檔案大小上限（單位：MB），預設為 100。

- 小於此大小的檔案：複製後會進行 SHA-256 hash 驗證
- 大於此大小的檔案：跳過驗證以加快速度
- 設定為 `0` 或 `null`：驗證所有檔案（不受大小限制）
- 使用 `--no-verify` 參數：可在執行時完全跳過驗證

**建議設定**：

| 使用情境 | 建議值 | 說明 |
|---------|-------|------|
| 本機硬碟 → 本機硬碟 | 500-1000 | 本機複製很可靠 |
| 本機 → USB 3.0 外接硬碟 | 200-500 | USB 傳輸較可靠 |
| 本機 → 網路磁碟 (NAS) | 100 ⭐ | 建議保持預設 |
| SSD → SSD | 1000 或跳過 | 非常可靠且快速 |

#### ignore_list
忽略規則清單，支援兩種模式：

**1. 根目錄鎖定模式（以 `/` 開頭）**

只比對來源根目錄下的路徑，不影響子目錄。

範例：
- `/Program Files`：只忽略 `D:/Program Files`，但不會忽略 `D:/Users/Documents/Program Files`
- `/Windows`：只忽略 `D:/Windows`

**2. 全域比對模式（無 `/` 開頭）**

檢查路徑中的每一個部分，支援萬用字元。

範例：
- `node_modules`：忽略所有名為 `node_modules` 的資料夾
- `*.tmp`：忽略所有 `.tmp` 副檔名的檔案
- `__pycache__`：忽略所有 Python 快取資料夾
- `.git`：忽略所有 Git 版本控制資料夾

### 常用忽略規則參考

**Windows 系統資料夾**：
```json
"/Program Files",
"/Program Files (x86)",
"/Windows",
"/ProgramData",
"/$Recycle.Bin",
"/System Volume Information"
```

**開發專案**：
```json
"node_modules",
".git",
"__pycache__",
".venv",
"venv",
"dist",
"build",
"*.pyc"
```

**暫存與快取檔案**：
```json
"*.tmp",
"*.log",
"*.cache",
".DS_Store",
"Thumbs.db",
"desktop.ini"
```

**同步工具**：
```json
"/.trash"
```

---

## 運作原理

### copy.py 備份流程

1. **讀取設定**：從 `config.json` 載入來源、目標路徑和忽略規則
2. **計算檔案總數**：先掃描一遍以顯示準確的進度資訊
3. **掃描來源**：使用 `os.walk` 遍歷來源目錄
4. **套用忽略規則**：動態修剪不需要的資料夾，提升效能
5. **檔案比對**：
   - 比較檔案大小
   - 比較修改時間（容許 2 秒誤差）
6. **複製檔案**：只複製新增或修改過的檔案（dry-run 模式下只顯示）
7. **完整性驗證**：
   - 根據檔案大小決定是否進行 SHA-256 hash 驗證
   - 可透過參數完全跳過驗證以加快速度
8. **統計報告**：顯示處理時間、已複製、已跳過、已忽略和錯誤的檔案數量

### sync.py 同步流程

1. **讀取設定**：從 `config.json` 載入來源、備份路徑和忽略規則
2. **掃描備份目錄**：遍歷備份目錄中的所有檔案和資料夾
3. **比對來源**：檢查每個項目在來源目錄中是否存在
4. **識別孤兒檔案**：找出在來源已刪除但備份仍存在的檔案
5. **執行操作**：
   - 預設：移動到 trash 資料夾
   - `--delete`：直接刪除
6. **統計報告**：顯示已處理和錯誤的項目數量

---

## 兩個工具的關係

| 工具 | 功能 | 用途 | 風險 |
|------|------|------|------|
| `copy.py` | 增量備份 | 將來源的新增/修改檔案複製到備份目錄 | 低（只增不減） |
| `sync.py` | 同步刪除 | 將備份目錄中已刪除的檔案移至 trash | 中（會移動檔案） |

**為什麼分成兩個工具？**

1. **安全性更高**：備份（只增）vs 同步（會刪/移動檔案）分離，降低誤操作風險
2. **關注點分離**：每個工具專注做好一件事
3. **靈活使用**：用戶可以選擇只備份不同步
4. **易於測試**：分離的設計更容易測試和除錯

---

## 注意事項

### 備份工具 (copy.py)

- **首次使用建議**：
  - 第一次執行前先使用 `--dry-run` 預覽，確認要備份的檔案是否符合預期
  - 確認忽略規則是否正確設定，避免備份不必要的大型資料夾
- **備份行為**：
  - 首次備份會複製所有檔案，之後只會複製有變更的檔案
  - 程式不會刪除備份目錄中的檔案，只會新增或更新
- **效能優化**：
  - 大檔案建議使用 `--verify-limit` 設定驗證上限，可大幅加快速度
  - 如果信任來源網路（如本機硬碟間複製），可使用 `--no-verify` 完全跳過驗證
  - 備份到網路磁碟建議保持 hash 驗證以確保資料完整性
- **錯誤處理**：
  - 遇到權限不足或檔案被鎖定時會跳過並記錄錯誤
  - 建議使用 `--log` 參數儲存日誌，方便事後檢查
  - 建議定期檢查錯誤報告，確保重要檔案有正確備份
- **系統權限**：
  - Windows 使用者建議以系統管理員身分執行，以避免權限問題
  - macOS/Linux 使用者可能需要使用 `sudo`（視來源目錄權限而定）

### 同步工具 (sync.py)

- **務必先預覽**：第一次執行前必須使用 `--dry-run` 預覽
- **trash 是安全網**：預設會移至 trash 而非直接刪除
- **定期清理 trash**：避免 trash 資料夾佔用過多空間
- **忽略 trash**：記得在 `ignore_list` 中加入 `/.trash`

---

## 常見問題

### Q: 這是增量備份嗎？

A: 是的！`copy.py` 只會複製新增或修改過的檔案。首次備份會複製所有檔案，之後只會複製有變更的檔案，大幅節省時間。

### Q: Hash 驗證上限需要調高嗎？

A: 預設 100 MB 適合大多數情況。如果是本機硬碟間備份，可以調高到 500-1000 MB；如果是網路磁碟，建議維持預設值。

### Q: trash 資料夾會佔用很多空間嗎？

A: 是的，trash 資料夾會保留所有已刪除的檔案。建議定期檢查並清理。

### Q: 可以自動清理 trash 資料夾嗎？

A: 為了安全起見，程式不會自動刪除 trash。請手動確認後刪除。

### Q: 誤刪檔案怎麼辦？

A: 如果使用預設模式（移至 trash），可以從 trash 資料夾中復原。如果使用 `--delete` 模式，檔案將無法復原。

### Q: 可以一次執行備份+同步嗎？

A: 可以寫成 shell script：
```bash
#!/bin/bash
python copy.py && python sync.py --dry-run
```

### Q: 程式碼品質如何？

A: 所有檔案都通過 Ruff、Mypy、Bandit 的代碼品質檢查，沒有任何警告或錯誤。

---

## 輸出範例

### copy.py 備份輸出

```
--- 開始備份任務 ---
來源: E:\
目的: F:\虛擬機備份

正在掃描檔案...
找到 10000 個檔案需要處理

[1/10000] (0.0%) [複製] documents/report.docx (0.52 MB)
[2/10000] (0.0%) [複製] photos/vacation.jpg (3.21 MB)
[3/10000] (0.0%) [跳過] old_backup/file.txt
...

--- 統計結果 ---
總處理時間: 125.34 秒
已複製: 150
已跳過: 9847
已忽略: 3
錯誤: 0
```

### sync.py 同步輸出

```
--- 開始同步任務 [預覽模式] ---
來源: E:\
備份: F:\虛擬機備份
動作: 移至 .trash
[注意] 這是預覽模式，不會實際執行操作

正在掃描孤兒檔案...
找到 15 個項目需要處理 (檔案: 12, 目錄: 3)

[1/15] [將移動目錄] old_project → .trash/old_project
[2/15] [將移動] deleted_file.txt → .trash/deleted_file.txt
[3/15] [將移動] temp/old_data.dat → .trash/temp/old_data.dat
...

--- 統計結果 ---
已處理: 15
錯誤: 0

[提示] 這是預覽模式，若要實際執行請移除 --dry-run 參數
```

---

## 更新日誌

### v2.0 (2025-12-26)

**新功能**：
- ✨ 新增 `sync.py` 檔案同步工具
- ✨ 新增 `common.py` 共用模組
- ✨ 新增進度顯示功能（顯示已處理/總數、百分比）
- ✨ 新增 dry-run 預覽模式
- ✨ 新增豐富的命令列參數支援
- ✨ 新增備份日誌功能
- ✨ 新增 Hash 驗證檔案大小閾值設定
- ✨ 新增錯誤詳情顯示

**改進**：
- 🐛 修正忽略規則的邏輯 bug
- 📊 改進統計資訊，顯示已忽略的檔案/資料夾數量
- ⚡ 效能優化：可選擇性跳過大檔案的 hash 驗證
- 🏗️ 架構重構：模組化設計，關注點分離

**代碼品質**：
- ✅ 所有檔案通過 Ruff、Mypy、Bandit 檢查
- ✅ 完整的型別標註
- ✅ 符合 PEP 8 標準

### v1.0

- 基本備份功能
- 增量備份
- 智慧型忽略規則
- 完整性驗證

---

## 授權

MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## 貢獻

歡迎提交 Issue 或 Pull Request！

## 聯絡方式

如有問題或建議，歡迎透過 GitHub Issues 聯繫。
