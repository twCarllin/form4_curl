# 安裝指南 🔧

## 低成本美國股票交易追蹤器 - 安裝步驟

---

## 方法 1: 自動安裝（推薦）⭐

### macOS / Linux

```bash
# 切換到專案目錄
cd /Users/carllin/Documents/work/form4_curl

# 執行自動安裝腳本
./run.sh
```

腳本會自動：
1. 檢查 Python 版本
2. 創建虛擬環境（如果不存在）
3. 安裝所有依賴套件
4. 啟動程式

### Windows

```batch
REM 切換到專案目錄
cd C:\path\to\form4_curl

REM 執行自動安裝腳本
run.bat
```

---

## 方法 2: 手動安裝

### 步驟 1: 確認 Python 版本

```bash
python3 --version
# 需要 Python 3.8 或更高版本
```

如果版本過低，請先升級 Python：
- **macOS**: 使用 Homebrew `brew install python@3.11`
- **Windows**: 從 [python.org](https://www.python.org/downloads/) 下載
- **Linux**: 使用套件管理器 `sudo apt install python3.11`

### 步驟 2: 創建虛擬環境（推薦）

```bash
# 在專案根目錄執行
cd /Users/carllin/Documents/work/form4_curl

# 創建虛擬環境
python3 -m venv venv

# 啟動虛擬環境
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 步驟 3: 安裝依賴套件

```bash
# 升級 pip
pip install --upgrade pip

# 安裝所有依賴
pip install -r requirements.txt
```

### 步驟 4: 驗證安裝

```bash
# 執行測試腳本
python test_setup.py
```

應該看到所有測試通過：

```
======================================================================
測試結果總結
======================================================================
Python 版本            : ✓ 通過
套件安裝                 : ✓ 通過
專案結構                 : ✓ 通過
配置檔案                 : ✓ 通過
檔案處理器                : ✓ 通過
解析器模組                : ✓ 通過
模擬資料收集               : ✓ 通過
----------------------------------------------------------------------
總計: 7/7 項測試通過

🎉 所有測試通過！系統已就緒。
```

---

## 依賴套件說明

### 核心套件

| 套件 | 版本 | 用途 |
|------|------|------|
| `requests` | ≥2.31.0 | HTTP 請求 |
| `pandas` | ≥2.0.0 | 資料處理 |
| `numpy` | ≥1.24.0 | 數值計算 |
| `lxml` | ≥4.9.0 | HTML/XML 解析 |
| `beautifulsoup4` | ≥4.12.0 | 網頁解析 |
| `pdfplumber` | ≥0.9.0 | PDF 解析 |
| `PyPDF2` | ≥3.0.0 | PDF 處理 |

### 排程系統

| 套件 | 版本 | 用途 |
|------|------|------|
| `APScheduler` | ≥3.10.0 | 定時任務排程 |
| `pytz` | ≥2023.3 | 時區處理 |

### 工具套件

| 套件 | 版本 | 用途 |
|------|------|------|
| `python-dateutil` | ≥2.8.0 | 日期處理 |
| `tqdm` | ≥4.65.0 | 進度條（可選）|

---

## 常見安裝問題

### 問題 1: pip 版本過舊

**錯誤訊息：**
```
ERROR: Could not find a version that satisfies the requirement...
```

**解決方法：**
```bash
pip install --upgrade pip
pip install --upgrade setuptools wheel
```

### 問題 2: lxml 安裝失敗（macOS）

**錯誤訊息：**
```
error: command 'clang' failed...
```

**解決方法：**
```bash
# 安裝 Xcode Command Line Tools
xcode-select --install

# 或使用 Homebrew 安裝 libxml2
brew install libxml2 libxslt
pip install lxml
```

### 問題 3: lxml 安裝失敗（Linux）

**解決方法：**
```bash
# Ubuntu/Debian
sudo apt-get install libxml2-dev libxslt1-dev python3-dev

# CentOS/RHEL
sudo yum install libxml2-devel libxslt-devel python3-devel

# 然後重新安裝
pip install lxml
```

### 問題 4: pdfplumber 安裝失敗（Windows）

**解決方法：**
```bash
# 先安裝 Microsoft C++ Build Tools
# 下載: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# 然後重新安裝
pip install pdfplumber
```

### 問題 5: 權限錯誤（macOS/Linux）

**錯誤訊息：**
```
Permission denied
```

**解決方法：**
```bash
# 不要使用 sudo pip install！
# 而是使用虛擬環境或 --user 標誌
pip install --user -r requirements.txt
```

### 問題 6: SSL 證書錯誤

**錯誤訊息：**
```
SSL: CERTIFICATE_VERIFY_FAILED
```

**解決方法：**
```bash
# macOS
/Applications/Python\ 3.x/Install\ Certificates.command

# 或更新 certifi
pip install --upgrade certifi
```

---

## 進階安裝選項

### 開發環境安裝

如果需要開發或測試：

```bash
# 安裝開發依賴
pip install -r requirements.txt

# 手動安裝開發工具
pip install pytest pytest-cov black flake8
```

### 最小化安裝

如果只需要基本功能：

```bash
# 只安裝必要套件
pip install requests pandas lxml APScheduler pytz python-dateutil
```

### Docker 安裝（可選）

創建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

建置與運行：

```bash
docker build -t stock-tracker .
docker run -v $(pwd)/data_archive:/app/data_archive stock-tracker
```

---

## 環境變數設定（可選）

如需使用環境變數，創建 `.env` 檔案：

```bash
# .env
DATA_ARCHIVE_PATH=/custom/path/to/data
DAILY_SCHEDULE_TIME=08:00
TIMEZONE=Asia/Taipei
LOG_LEVEL=DEBUG
```

然後安裝 `python-dotenv`：

```bash
pip install python-dotenv
```

並在 `config.py` 中載入：

```python
from dotenv import load_dotenv
load_dotenv()
```

---

## 驗證安裝清單 ✅

安裝完成後，確認以下項目：

- [ ] Python 3.8+ 已安裝
- [ ] 虛擬環境已創建並啟動
- [ ] 所有依賴套件已安裝
- [ ] `test_setup.py` 所有測試通過
- [ ] `data_archive/` 目錄可以創建
- [ ] `logs/` 目錄可以創建
- [ ] 可以成功執行 `python main.py`

---

## 下一步

安裝完成後：

1. 📖 閱讀 [QUICKSTART.md](QUICKSTART.md) - 5分鐘快速入門
2. ⚙️ 查看 [config.py](config.py) - 根據需求調整配置
3. 🚀 執行 `python main.py` - 開始收集資料
4. 📊 使用 `python analyze_data.py` - 分析收集的資料

---

## 卸載

如需移除專案：

```bash
# 停用虛擬環境
deactivate

# 刪除虛擬環境
rm -rf venv/

# 可選：刪除資料和日誌
rm -rf data_archive/ logs/

# 可選：刪除整個專案
cd ..
rm -rf form4_curl/
```

---

## 技術支援

如遇到安裝問題：

1. 📝 查看 `logs/tracker.log` 日誌
2. 🔍 搜尋錯誤訊息
3. 📧 提交 Issue
4. 💬 查看專案文檔

---

**祝安裝順利！** 🎉

