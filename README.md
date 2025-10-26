# 低成本美國股票交易追蹤器 📊

**Insider & Congressional Trade Tracker (每日資料夾儲存版)**

全自動化、零付費 API 的 Python 專案，每天追蹤並儲存美國國會議員和公司內部人士的股票交易資訊。

> **⚠️ 本專案使用 AI 輔助開發**  
> 此程式碼由 AI (Claude) 協助生成和優化。使用前請仔細測試，並遵守相關法律法規。

---

## 📋 專案特色

✅ **零成本方案**  
- 無需付費 API
- 使用公開資料來源（SEC EDGAR、Congress Disclosures）
- 純 Python 標準庫與開源套件

✅ **每日資料夾儲存**  
- 自動創建以日期命名的資料夾（例如：`2025-10-24/`）
- 每日完整資料快照，方便追溯與比對
- CSV 格式，Excel 可直接開啟

✅ **全自動化運行**  
- APScheduler 定時排程（⚠️ 尚未完整測試）
- 可設定每日固定時間自動執行
- 完整的日誌記錄與錯誤處理

✅ **雙重資料來源**  
- SEC Form 4：公司內部人士交易（XML 解析）
- Congress Disclosures：國會議員交易

---

## 🗂️ 專案結構

```
form4_curl/
├── main.py                          # 主程序入口（自動排程）
├── manual_collect.py                # 手動執行腳本
├── config.py                        # 配置文件
├── requirements.txt                 # Python 依賴套件
├── .gitignore                       # Git 忽略規則
├── README.md                        # 本說明文件
├── QUICKSTART.md                    # 快速開始指南
├── INSTALLATION.md                  # 安裝說明
├── PROJECT_OVERVIEW.md              # 專案概覽
├── DATA_SOURCE_GUIDE.md             # 資料來源使用指南
│
├── data_parsers/                    # 資料解析模組
│   ├── __init__.py
│   ├── sec_parser.py                # SEC Form 4 解析器（XML 解析）
│   └── congress_parser.py           # 國會交易解析器
│
├── utils/                           # 工具模組
│   ├── __init__.py
│   └── file_handler.py              # 檔案處理（含日期資料夾邏輯）
│
├── analyze_data.py                  # 資料分析輔助工具
├── test_setup.py                    # 系統測試腳本
├── example_config.py                # 配置範例
└── run.sh                           # Linux/macOS 啟動腳本
```

**註：以下目錄會在運行時自動創建，但不納入版本控制（已加入 .gitignore）**
- `data_archive/` - 每日交易資料儲存目錄
- `logs/` - 日誌檔案目錄
- `venv/` - Python 虛擬環境

---

## 🚀 快速開始

### 1. 環境需求

- **Python 3.8+**
- **作業系統**: Windows / macOS / Linux

### 2. 安裝

```bash
# 1. 克隆或下載專案
cd form4_curl

# 2. 建立虛擬環境（建議）
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 3. 安裝依賴套件
pip install -r requirements.txt
```

### 3. 執行

```bash
# 方式 A：自動排程模式（⚠️ 排程功能尚未完整測試）
python main.py

# 方式 B：手動執行一次（推薦）
python manual_collect.py --source insider --sec-days 7
```

詳細使用說明請參閱 `QUICKSTART.md`

---

## 📊 輸出資料格式

### 內部人士交易 CSV 欄位

| 欄位 | 說明 | 範例 |
|------|------|------|
| `Filing Date` | 申報日期 | 2025-10-24 |
| `Transaction Date` | 交易日期 | 2025-10-22 |
| `Company` | 公司名稱 | Apple Inc. |
| `CIK` | SEC 公司識別碼 | 0000320193 |
| `Insider Name` | 內部人士姓名 | Tim Cook |
| `Title` | 職位 | CEO |
| `Is Director` | 是否為董事 | True/False |
| `Is Officer` | 是否為高管 | True/False |
| `Security` | 證券名稱 | Common Stock |
| `Transaction Code` | 交易代碼 | S |
| `Transaction Type` | 交易類型 | Open Market Sale |
| `Shares` | 股數 | 10000.0 |
| `Price per Share` | 每股價格 | 150.25 |
| `Transaction Value` | 交易總額 | 1502500.0 |
| `Shares Owned After` | 交易後持股 | 500000.0 |
| `Ownership` | 持股類型 | D (Direct) |
| `Is Derivative` | 是否為衍生品 | False |
| `Link` | 原始文件連結 | https://... |

### 國會議員交易 CSV 欄位

| 欄位 | 說明 | 範例 |
|------|------|------|
| `disclosure_date` | 揭露日期 | 2025-10-24 |
| `transaction_date` | 交易日期 | 2025-10-20 |
| `member` | 議員姓名 | John Doe |
| `chamber` | 院別 | House/Senate |
| `ticker` | 股票代碼 | AAPL |
| `asset_description` | 資產描述 | Apple Inc. |
| `transaction_type` | 交易類型 | Purchase/Sale |
| `amount` | 金額範圍 | $15,001 - $50,000 |
| `representative` | 代表名稱 | Rep. John Doe |
| `district` | 選區 | CA-12 |

---

## ⚙️ 主要配置

主要配置項目在 `config.py` 中：

```python
# 排程時間
DAILY_SCHEDULE_TIME = "09:00"        # 每天早上 9:00 執行
TIMEZONE = "America/New_York"        # 美東時間

# 資料解析設定
SEC_FORM4_DETAIL_LIMIT = 20          # 每次解析的 Form 4 數量
CONGRESS_SEARCH_DAYS = 30            # 國會交易追溯天數

# 請求設定
REQUEST_DELAY = 0.5                  # 請求間隔（秒）- SEC 要求最小 0.5 秒
MAX_RETRIES = 2                      # 請求重試次數

# 數據來源選擇
DEFAULT_DATA_SOURCE = 'both'         # 'both', 'insider', 'congress'
USE_MOCK_CONGRESS_DATA = True        # 國會數據是否使用模擬資料
```

---

## 📄 授權聲明

本專案僅供教育與研究用途。

**資料來源聲明：**
- SEC EDGAR 資料屬公開資訊
- 國會交易揭露屬公開資訊
- 請遵守各資料來源的使用條款
- 爬取時請設定適當的請求間隔，避免對伺服器造成負擔

**使用限制：**
- SEC EDGAR 要求每秒請求不超過 10 次
- 必須在 User-Agent 中包含聯絡信息
- 本專案已在 `config.py` 中設置 `REQUEST_DELAY = 0.5` 秒

---

## ⚖️ 免責聲明

本專案僅供教育和研究用途。使用本專案時，請注意：

1. **合規使用**：請遵守 SEC EDGAR 的使用規範，每秒請求不超過 10 次
2. **資料準確性**：資料來自公開來源，但不保證完全準確，請以官方資料為準
3. **投資建議**：本專案不提供任何投資建議，請自行判斷和承擔投資風險
4. **AI 生成**：本程式由 AI 輔助開發，使用前請進行充分測試
5. **數據延遲**：資料可能存在延遲，不適合用於即時交易決策
6. **使用責任**：使用者應自行驗證資料準確性並承擔所有使用風險

