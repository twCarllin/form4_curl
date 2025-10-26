# 專案概覽 📋

## 低成本美國股票交易追蹤器

**Insider & Congressional Trade Tracker (每日資料夾儲存版)**

---

## 📁 完整檔案結構

```
form4_curl/
│
├── 📄 核心程式檔案
│   ├── main.py                      # 主程式入口 + APScheduler 排程器
│   ├── config.py                    # 配置文件（所有設定集中管理）
│   ├── requirements.txt             # Python 依賴套件清單
│   └── .gitignore                   # Git 忽略規則
│
├── 🔧 工具程式
│   ├── manual_collect.py            # 手動資料收集工具
│   ├── analyze_data.py              # 資料分析工具
│   ├── test_setup.py                # 系統測試腳本
│   └── example_config.py            # 配置範例檔案
│
├── 🚀 啟動腳本
│   ├── run.sh                       # Linux/macOS 啟動腳本
│   └── run.bat                      # Windows 啟動腳本
│
├── 📚 文檔
│   ├── README.md                    # 完整專案說明文檔
│   ├── QUICKSTART.md                # 5分鐘快速入門指南
│   └── PROJECT_OVERVIEW.md          # 本檔案（專案概覽）
│
├── 📦 模組目錄
│   ├── data_parsers/                # 資料解析器模組
│   │   ├── __init__.py
│   │   ├── sec_parser.py            # SEC Form 4 解析器
│   │   └── congress_parser.py       # 國會交易解析器
│   │
│   └── utils/                       # 工具模組
│       ├── __init__.py
│       └── file_handler.py          # 檔案處理器（每日資料夾管理）
│
├── 📊 資料輸出目錄（執行後自動創建）
│   └── data_archive/
│       ├── 2025-10-24/
│       │   ├── insider_trades_20251024.csv
│       │   └── congress_trades_20251024.csv
│       ├── 2025-10-25/
│       │   ├── insider_trades_20251025.csv
│       │   └── congress_trades_20251025.csv
│       └── ...
│
└── 📝 日誌目錄（執行後自動創建）
    └── logs/
        └── tracker.log
```

---

## 🎯 核心功能模組

### 1. 主程式模組 (`main.py`)

**功能：**
- 程式入口點
- APScheduler 排程器設定
- 整合資料收集流程
- 日誌系統初始化

**關鍵函式：**
- `setup_logging()` - 設定日誌系統
- `collect_and_save_trades()` - 主要資料收集函式
- `setup_scheduler()` - 設定定時排程
- `main()` - 程式主函式

### 2. 配置模組 (`config.py`)

**功能：**
- 集中管理所有配置參數
- 路徑設定
- 排程設定
- 資料來源 URL

**重要設定：**
- `DATA_ARCHIVE_DIR` - 資料儲存路徑
- `DAILY_SCHEDULE_TIME` - 執行時間
- `TIMEZONE` - 時區設定
- `ENABLE_SCHEDULER` - 排程開關
- `RUN_ON_STARTUP` - 啟動時執行開關

### 3. SEC Form 4 解析器 (`data_parsers/sec_parser.py`)

**功能：**
- 爬取 SEC EDGAR 網站
- 解析 Form 4 申報資料
- 提取內部人士交易資訊

**主要類別：**
- `SECForm4Parser` - 解析器類別

**便捷函式：**
- `get_insider_trades(days=1)` - 獲取內部人士交易

**資料欄位：**
- Filing Date - 申報日期
- Company - 公司名稱
- CIK - SEC 公司識別碼
- Form Type - 表單類型
- Transaction Type - 交易類型
- Shares - 股數
- Price - 價格
- Value - 總金額
- Link - 原始文件連結

### 4. 國會交易解析器 (`data_parsers/congress_parser.py`)

**功能：**
- 獲取國會議員股票交易揭露資料
- 支援模擬資料模式（開發測試用）
- 可擴展以支援真實資料爬取

**主要類別：**
- `CongressTradeParser` - 解析器類別

**便捷函式：**
- `get_congress_trades(days=30, use_mock=True)` - 獲取國會交易

**資料欄位：**
- disclosure_date - 揭露日期
- transaction_date - 交易日期
- member - 議員姓名
- chamber - 院別 (House/Senate)
- ticker - 股票代碼
- asset_description - 資產描述
- transaction_type - 交易類型
- amount - 金額範圍
- representative - 代表名稱
- district - 選區

### 5. 檔案處理器 (`utils/file_handler.py`)

**功能：**
- 每日資料夾管理
- CSV 檔案儲存
- 資料讀取
- 歷史資料夾列表

**主要類別：**
- `FileHandler` - 檔案處理器類別

**關鍵方法：**
- `get_daily_folder_path(date)` - 獲取當日資料夾路徑
- `create_daily_folder(date)` - 創建當日資料夾
- `save_daily_results(insider_df, congress_df, date)` - 儲存結果
- `load_daily_data(date)` - 載入指定日期資料
- `get_all_daily_folders()` - 獲取所有資料夾列表

**便捷函式：**
- `save_daily_results(insider_df, congress_df, date=None)`

---

## 🛠️ 工具程式

### 1. 手動收集工具 (`manual_collect.py`)

**用途：**
- 手動執行資料收集（不使用排程器）
- 指定日期收集
- 批量收集多天資料

**使用範例：**
```bash
# 收集今天的資料
python manual_collect.py

# 收集指定日期
python manual_collect.py --date 2025-10-20

# 收集最近 7 天
python manual_collect.py --days 7

# SEC 資料回溯 3 天
python manual_collect.py --sec-days 3

# 使用真實國會資料
python manual_collect.py --real-congress
```

### 2. 資料分析工具 (`analyze_data.py`)

**用途：**
- 分析歷史交易資料
- 生成統計報告
- 匯出分析結果

**使用範例：**
```bash
# 生成分析報告
python analyze_data.py

# 匯出分析結果
python analyze_data.py --export --output-dir results
```

**分析功能：**
- 最熱門交易股票統計
- 各議員交易統計
- 時間趨勢分析
- 完整摘要報告

### 3. 系統測試工具 (`test_setup.py`)

**用途：**
- 測試環境配置
- 檢查套件安裝
- 驗證專案結構
- 測試各模組功能

**使用範例：**
```bash
python test_setup.py
```

**測試項目：**
- ✅ Python 版本檢查
- ✅ 必要套件安裝檢查
- ✅ 專案結構驗證
- ✅ 配置檔案檢查
- ✅ 檔案處理器測試
- ✅ 解析器模組測試
- ✅ 模擬資料收集測試

---

## 🚀 快速啟動腳本

### Linux/macOS (`run.sh`)

**功能：**
- 自動檢查 Python 版本
- 創建並啟動虛擬環境
- 安裝所有依賴
- 執行主程式

**使用：**
```bash
chmod +x run.sh
./run.sh
```

### Windows (`run.bat`)

**功能：**
- 與 Linux/macOS 版本相同
- 針對 Windows 環境優化

**使用：**
```bash
run.bat
```

---

## 📊 資料流程

```
┌─────────────────────────────────────────────────────────────┐
│                      定時排程器 (APScheduler)                  │
│                   每日 09:00 (可配置) 觸發                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │  主程式 (main.py)           │
        │  collect_and_save_trades()  │
        └────────┬───────────┬────────┘
                 │           │
         ┌───────▼──────┐  ┌▼────────────────┐
         │ SEC Parser   │  │ Congress Parser │
         │ (sec_parser) │  │ (congress_parser)│
         └───────┬──────┘  └┬────────────────┘
                 │           │
                 │           │
         ┌───────▼───────────▼──────┐
         │   獲取交易資料 DataFrame  │
         │   - insider_df           │
         │   - congress_df          │
         └───────┬──────────────────┘
                 │
                 ▼
         ┌───────────────────────┐
         │  File Handler         │
         │  save_daily_results() │
         └───────┬───────────────┘
                 │
                 ▼
    ┌────────────────────────────────┐
    │  data_archive/                 │
    │    └── 2025-10-24/             │
    │        ├── insider_trades.csv  │
    │        └── congress_trades.csv │
    └────────────────────────────────┘
```

---

## ⚙️ 配置選項詳解

### 基本配置

| 選項 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `PROJECT_ROOT` | Path | 自動偵測 | 專案根目錄 |
| `DATA_ARCHIVE_DIR` | Path | `data_archive/` | 資料儲存目錄 |
| `LOG_DIR` | Path | `logs/` | 日誌目錄 |
| `LOG_LEVEL` | str | `"INFO"` | 日誌等級 |

### 排程配置

| 選項 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `DAILY_SCHEDULE_TIME` | str | `"09:00"` | 每日執行時間 |
| `TIMEZONE` | str | `"America/New_York"` | 時區 |
| `ENABLE_SCHEDULER` | bool | `True` | 啟用排程器 |
| `RUN_ON_STARTUP` | bool | `True` | 啟動時執行 |

### 資料來源配置

| 選項 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `SEC_FORM4_URL` | str | SEC EDGAR URL | SEC Form 4 網址 |
| `SEC_BASE_URL` | str | SEC 主站 | SEC 基礎 URL |
| `HOUSE_DISCLOSURE_URL` | str | House URL | 眾議院揭露網址 |
| `SENATE_DISCLOSURE_URL` | str | Senate URL | 參議院揭露網址 |

### 請求配置

| 選項 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `REQUEST_TIMEOUT` | int | `30` | 請求超時（秒） |
| `MAX_RETRIES` | int | `3` | 最大重試次數 |
| `REQUEST_DELAY` | int | `2` | 請求間隔（秒） |

### 檔案配置

| 選項 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `CSV_ENCODING` | str | `"utf-8-sig"` | CSV 編碼 |
| `DATE_FORMAT` | str | `"%Y-%m-%d"` | 日期格式 |
| `INSIDER_CSV_TEMPLATE` | str | `"insider_trades_{date}.csv"` | 內部人士 CSV 名稱 |
| `CONGRESS_CSV_TEMPLATE` | str | `"congress_trades_{date}.csv"` | 國會議員 CSV 名稱 |

---

## 🔄 典型工作流程

### 自動化執行流程

1. **啟動程式**
   ```bash
   python main.py
   ```

2. **初始化**
   - 載入配置
   - 設定日誌系統
   - 檢查資料夾結構

3. **立即執行（如啟用 RUN_ON_STARTUP）**
   - 收集 SEC Form 4 資料
   - 收集國會交易資料
   - 儲存至當日資料夾

4. **啟動排程器**
   - 根據 DAILY_SCHEDULE_TIME 設定
   - 等待下次執行時間

5. **定時執行**
   - 每日自動執行資料收集
   - 記錄日誌
   - 儲存結果

### 手動執行流程

1. **單次收集**
   ```bash
   python manual_collect.py
   ```

2. **資料分析**
   ```bash
   python analyze_data.py --export
   ```

3. **查看結果**
   - 檢視 `data_archive/` 中的 CSV 檔案
   - 查看 `logs/tracker.log` 日誌

---

## 📈 擴展建議

### 1. 真實國會資料爬取

**目前狀態：** 使用模擬資料

**實作方向：**
- 使用 Selenium 處理 JavaScript 渲染的網站
- 整合 Capitol Trades API
- 解析 House/Senate PDF 文件

**修改檔案：**
- `data_parsers/congress_parser.py`

### 2. 資料庫儲存

**目前狀態：** CSV 檔案儲存

**實作方向：**
- SQLite 本地資料庫
- PostgreSQL 生產環境
- 添加資料去重邏輯

**新增檔案：**
- `utils/database.py`

### 3. 網頁儀表板

**實作方向：**
- 使用 Streamlit 或 Dash
- 即時資料視覺化
- 互動式查詢介面

**新增檔案：**
- `web_dashboard.py`

### 4. 警報系統

**實作方向：**
- 重大交易通知
- Email 或 Telegram 推送
- 自訂警報條件

**新增檔案：**
- `utils/alerts.py`

### 5. 更多資料來源

**可添加：**
- SEC Form 13F（機構持股）
- Insider News（內部人士新聞）
- Earnings Calendar（財報日曆）

**新增檔案：**
- `data_parsers/form_13f_parser.py`
- `data_parsers/news_parser.py`

---

## 🐛 除錯指南

### 查看日誌

```bash
# 即時查看日誌
tail -f logs/tracker.log

# 搜尋錯誤
grep ERROR logs/tracker.log

# 查看最近 50 行
tail -n 50 logs/tracker.log
```

### 常見問題排查

1. **模組導入錯誤**
   - 確保在專案根目錄執行
   - 檢查虛擬環境是否啟動

2. **資料夾創建失敗**
   - 檢查 `DATA_ARCHIVE_DIR` 路徑權限
   - 確認磁碟空間充足

3. **排程未執行**
   - 檢查 `ENABLE_SCHEDULER` 設定
   - 驗證時區設定正確
   - 確認程式持續運行

4. **請求失敗**
   - 增加 `REQUEST_DELAY`
   - 檢查網路連線
   - 查看是否被目標網站封鎖

---

## 📝 授權與聲明

**資料來源：**
- SEC EDGAR - 公開資料
- House/Senate Disclosures - 公開資料

**使用建議：**
- 僅供教育與研究
- 遵守資料來源使用條款
- 設定適當的請求間隔
- 不構成投資建議

---

## 📞 支援資源

- 📖 **完整文檔**: [README.md](README.md)
- 🚀 **快速開始**: [QUICKSTART.md](QUICKSTART.md)
- ⚙️ **配置範例**: [example_config.py](example_config.py)
- 🔧 **系統測試**: `python test_setup.py`

---

**專案版本**: 1.0.0  
**最後更新**: 2025-10-24  
**Python 版本**: 3.8+

---

**祝您使用愉快！** 🎉📊✨

