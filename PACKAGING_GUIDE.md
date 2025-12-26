# PyInstaller 打包 EXE 詳細操作指南

本指南將逐步說明如何將 Python 備份工具打包成 Windows 可執行檔（.exe）。

---

## 📋 準備工作

### 1. 確認 Python 環境

```bash
# 檢查 Python 版本（建議 3.8 以上）
python --version

# 檢查 pip 版本
pip --version
```

### 2. 安裝 PyInstaller

```bash
pip install pyinstaller
```

安裝完成後確認：
```bash
pyinstaller --version
```

---

## 🔧 打包步驟

### 步驟 1：進入專案目錄

```bash
cd /Users/bakery/Downloads/copy
```

### 步驟 2：打包備份工具（copy.py）

```bash
pyinstaller --onefile --name backup-tool copy.py
```

執行後會看到：
```
Building EXE from EXE-00.toc completed successfully.
```

生成的檔案位置：`dist/backup-tool.exe`

### 步驟 3：打包同步工具（sync.py）

```bash
pyinstaller --onefile --name sync-tool sync.py
```

生成的檔案位置：`dist/sync-tool.exe`

### 步驟 4：複製必要檔案

將設定檔複製到 `dist` 資料夾：

```bash
# Windows
copy config.json dist\
copy README.md dist\

# macOS/Linux
cp config.json dist/
cp README.md dist/
```

---

## 🎯 打包參數說明

### 基本參數

```bash
pyinstaller [選項] script.py
```

| 參數 | 說明 | 範例 |
|------|------|------|
| `--onefile` | 打包成單一 exe 檔案 | `--onefile` |
| `--name` | 指定輸出檔名 | `--name backup-tool` |
| `--icon` | 設定程式圖示 | `--icon=app.ico` |
| `--add-data` | 打包額外檔案 | `--add-data "config.json;."` |
| `--clean` | 清理暫存檔後打包 | `--clean` |

### 進階參數

```bash
pyinstaller --onefile --name backup-tool --clean --add-data "config.json;." copy.py
```

**說明**：
- 打包成單一 exe
- 命名為 `backup-tool.exe`
- 清理舊的暫存檔
- 將 config.json 一起打包（注意：Windows 用 `;` 分隔，Linux/Mac 用 `:`）

---

## 📦 完整打包流程

### 方案 A：最簡單的打包方式

```bash
# 1. 打包備份工具
pyinstaller --onefile --name backup-tool copy.py

# 2. 打包同步工具
pyinstaller --onefile --name sync-tool sync.py

# 3. 手動複製 config.json 到 dist 資料夾
copy config.json dist\
```

### 方案 B：包含設定檔的打包（不建議）

```bash
pyinstaller --onefile --name backup-tool --add-data "config.json;." copy.py
```

⚠️ **注意**：此方式會將 config.json 打包進 exe，修改設定檔需要重新打包。

**建議做法**：將 config.json 放在 exe 同目錄，方便使用者修改設定。

---

## 🧪 測試打包結果

### 1. 在開發環境測試

```bash
cd dist

# 測試備份工具（預覽模式）
backup-tool.exe --dry-run

# 測試同步工具（預覽模式）
sync-tool.exe --dry-run
```

### 2. 在乾淨的 Windows 環境測試

為確保 exe 可在沒有 Python 的電腦上執行：

1. 將 `dist` 資料夾複製到沒有安裝 Python 的 Windows 電腦
2. 確認包含以下檔案：
   - `backup-tool.exe`
   - `sync-tool.exe`
   - `config.json`
3. 執行測試

---

## 🛠️ 建立便利的批次檔

為了方便使用，可以建立批次檔（.bat）快速執行常用操作。

### backup-preview.bat（預覽備份）

```batch
@echo off
chcp 65001 >nul
echo ========================================
echo 備份工具 - 預覽模式
echo ========================================
echo.
backup-tool.exe --dry-run --verbose
echo.
echo ========================================
echo 預覽完成！若要實際執行請使用 backup.bat
echo ========================================
pause
```

**注意**：`chcp 65001 >nul` 設定命令提示字元使用 UTF-8 編碼，避免中文亂碼。

### backup.bat（執行備份）

```batch
@echo off
chcp 65001 >nul
echo ========================================
echo 備份工具 - 執行模式
echo ========================================
echo.
backup-tool.exe --verbose --log backup_%date:~0,4%%date:~5,2%%date:~8,2%.log
echo.
echo ========================================
echo 備份完成！
echo ========================================
pause
```

### sync-preview.bat（預覽同步）

```batch
@echo off
chcp 65001 >nul
echo ========================================
echo 同步工具 - 預覽模式
echo ========================================
echo.
sync-tool.exe --dry-run --verbose
echo.
echo ========================================
echo 預覽完成！若確認無誤請執行 sync.bat
echo ========================================
pause
```

### sync.bat（執行同步）

```batch
@echo off
chcp 65001 >nul
echo ========================================
echo 同步工具 - 移至 Trash 資料夾
echo ========================================
echo.
echo 警告：此操作會將已刪除的檔案移至 trash 資料夾
echo.
set /p confirm=確定要繼續嗎？(y/N):
if /i not "%confirm%"=="y" (
    echo 操作已取消
    pause
    exit /b
)
echo.
sync-tool.exe --verbose
echo.
echo ========================================
echo 同步完成！
echo ========================================
pause
```

---

## 📁 發布檔案結構

建議的發布目錄結構：

```
backup-tools-v1.0/
│
├── 📄 backup-tool.exe          # 備份工具主程式
├── 📄 sync-tool.exe            # 同步工具主程式
├── 📄 config.json              # 設定檔（必須根據實際環境修改）
├── 📄 README.md                # 使用說明
│
├── 📄 backup-preview.bat       # 預覽備份操作
├── 📄 backup.bat               # 執行備份
├── 📄 sync-preview.bat         # 預覽同步操作
├── 📄 sync.bat                 # 執行同步
│
└── 📁 logs/                    # 日誌檔資料夾（可選）
```

---

## 🚀 完整打包與發布腳本

建立一個自動化打包腳本 `build.bat`：

```batch
@echo off
echo ========================================
echo 開始打包備份工具
echo ========================================

REM 清理舊的打包檔案
echo [1/6] 清理舊檔案...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.spec del /q *.spec

REM 打包備份工具
echo [2/6] 打包 backup-tool.exe...
pyinstaller --onefile --name backup-tool --clean copy.py

REM 打包同步工具
echo [3/6] 打包 sync-tool.exe...
pyinstaller --onefile --name sync-tool --clean sync.py

REM 複製必要檔案
echo [4/6] 複製設定檔與說明文件...
copy config.json dist\
copy README.md dist\

REM 建立批次檔
echo [5/6] 建立便利批次檔...
(
echo @echo off
echo chcp 65001 ^>nul
echo backup-tool.exe --dry-run --verbose
echo pause
) > dist\backup-preview.bat

(
echo @echo off
echo chcp 65001 ^>nul
echo backup-tool.exe --verbose --log backup.log
echo pause
) > dist\backup.bat

(
echo @echo off
echo chcp 65001 ^>nul
echo sync-tool.exe --dry-run --verbose
echo pause
) > dist\sync-preview.bat

(
echo @echo off
echo chcp 65001 ^>nul
echo sync-tool.exe --verbose
echo pause
) > dist\sync.bat

REM 清理暫存檔
echo [6/6] 清理暫存檔...
rmdir /s /q build
del /q *.spec

echo.
echo ========================================
echo 打包完成！
echo 輸出位置: dist\
echo ========================================
pause
```

使用方式：
```bash
build.bat
```

---

## ❓ 常見問題

### Q1：打包後的 exe 檔案很大（30-50 MB）

**A**：這是正常的，因為 PyInstaller 會將整個 Python 執行環境打包進去。如果需要縮小檔案：

1. 使用 `--exclude-module` 排除不需要的模組
2. 使用 `UPX` 壓縮：
   ```bash
   pip install pyinstaller[encryption]
   pyinstaller --onefile --upx-dir=/path/to/upx copy.py
   ```

### Q2：防毒軟體誤報病毒

**A**：PyInstaller 打包的 exe 可能被誤判為病毒，這是常見問題。解決方法：

1. 向防毒軟體回報誤判
2. 將檔案加入防毒軟體白名單

### Q3：執行 exe 時找不到 config.json

**A**：確保 `config.json` 與 exe 放在同一目錄，或使用絕對路徑：

```bash
backup-tool.exe --config "C:\backup\config.json"
```

### Q4：如何在 macOS/Linux 打包

**A**：PyInstaller 支援跨平台，但打包出的執行檔只能在相同作業系統執行：

- Windows 打包 → .exe（只能在 Windows 執行）
- macOS 打包 → 二進位檔（只能在 macOS 執行）
- Linux 打包 → 二進位檔（只能在 Linux 執行）

macOS/Linux 打包指令：
```bash
pyinstaller --onefile --name backup-tool copy.py
```

### Q5：如何更新版本

每次更新程式碼後：

```bash
# 清理舊檔案
pyinstaller --clean --onefile --name backup-tool copy.py

# 或直接使用 build.bat 自動化腳本
build.bat
```

### Q6：批次檔執行時中文顯示亂碼

**A**：這是 Windows 批次檔編碼問題，有兩種解決方法：

**方法 1（推薦）**：在批次檔開頭加入編碼設定
```batch
@echo off
chcp 65001 >nul
echo 中文測試
```

`chcp 65001` 會將命令提示字元切換到 UTF-8 編碼。

**方法 2**：將批次檔存成 ANSI/Big5 編碼
1. 用記事本開啟 `.bat` 檔案
2. 另存新檔
3. 編碼選擇「ANSI」（不要選 UTF-8）
4. 儲存

**方法 3**：改用 PowerShell 腳本（`.ps1`）
PowerShell 原生支援 UTF-8，不會有亂碼問題：
```powershell
Write-Host "中文測試正常顯示" -ForegroundColor Green
.\backup-tool.exe --dry-run
```

---

## 📌 最佳實務建議

### ✅ 建議做法

1. **版本管理**
   - 在檔名加入版本號：`backup-tool-v1.0.exe`
   - 在程式中加入 `--version` 參數顯示版本

2. **測試流程**
   - 先在開發環境測試 exe
   - 再在乾淨的 Windows 環境測試
   - 確認所有功能正常

3. **使用者友善**
   - 提供批次檔快捷方式
   - 附上詳細的 README.md
   - config.json 加入註解說明

4. **錯誤處理**
   - 確保程式有完善的錯誤訊息
   - 使用 `--log` 參數記錄執行日誌

### ❌ 避免的錯誤

1. ❌ 將 config.json 打包進 exe（難以修改設定）
2. ❌ 沒有在乾淨環境測試（可能缺少依賴）
3. ❌ 直接發布 dist 資料夾（包含不必要的檔案）
4. ❌ 沒有提供使用說明文件

---

## 🎓 進階技巧

### 自訂圖示

1. 準備 `.ico` 檔案（256x256 像素）
2. 打包時加入 `--icon` 參數：

```bash
pyinstaller --onefile --name backup-tool --icon=backup.ico copy.py
```

### 隱藏命令列視窗（不建議）

如果不需要看執行過程：

```bash
pyinstaller --onefile --noconsole --name backup-tool copy.py
```

⚠️ **注意**：此工具需要顯示執行進度，不建議使用 `--noconsole`。

### 加入版本資訊（Windows）

建立 `version.txt`：

```
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    OS=0x40004,
    fileType=0x1,
  ),
  kids=[
    StringFileInfo([
      StringTable('040904B0', [
        StringStruct('CompanyName', 'Your Name'),
        StringStruct('FileDescription', 'Backup Tool'),
        StringStruct('FileVersion', '1.0.0.0'),
        StringStruct('ProductName', 'Backup Tool'),
        StringStruct('ProductVersion', '1.0.0.0'),
      ])
    ]),
  ]
)
```

打包時：
```bash
pyinstaller --onefile --version-file=version.txt copy.py
```

---

## 📞 技術支援

如遇到打包問題，請檢查：

1. PyInstaller 官方文件：https://pyinstaller.org/
2. 常見問題：https://github.com/pyinstaller/pyinstaller/wiki
3. 確認 Python 版本相容性

---

**最後更新**：2025-12-26
**PyInstaller 版本**：6.0+
**Python 版本**：3.12+
