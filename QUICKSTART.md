# 快速入門指南 🚀

## 5 分鐘快速開始

### 步驟 1: 安裝依賴

```bash
# 建議先創建虛擬環境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝套件
pip install -r requirements.txt
```

### 步驟 2: 立即測試運行

```bash
# 直接執行主程式
python main.py
```

程式會：
1. ✅ 立即執行一次資料收集
2. ✅ 創建 `data_archive/2025-10-24/` 資料夾（以今天日期為例）
3. ✅ 儲存兩個 CSV 檔案
4. ✅ 啟動排程器，等待下次定時執行

### 步驟 3: 查看結果

```bash
# 查看生成的資料夾
ls -la data_archive/

# 查看 CSV 檔案
cat data_archive/2025-10-24/insider_trades_20251024.csv
cat data_archive/2025-10-24/congress_trades_20251024.csv
```

---

## 使用快速啟動腳本

### macOS / Linux

```bash
./run.sh
```

### Windows

```bash
run.bat
```

這些腳本會自動：
- 檢查 Python 版本
- 創建虛擬環境（如果不存在）
- 安裝所有依賴
- 啟動程式

---

## 常見使用場景

### 場景 1: 只想執行一次（不排程）

修改 `config.py`：

```python
ENABLE_SCHEDULER = False  # 停用排程器
RUN_ON_STARTUP = True     # 啟動時執行
```

### 場景 2: 手動收集特定日期的資料

```bash
# 收集今天的資料
python manual_collect.py

# 收集指定日期
python manual_collect.py --date 2025-10-20

# 收集最近 7 天
python manual_collect.py --days 7
```

### 場景 3: 更改排程時間

修改 `config.py`：

```python
DAILY_SCHEDULE_TIME = "06:00"  # 改為早上 6 點
```

### 場景 4: 分析收集的資料

```bash
# 生成分析報告
python analyze_data.py

# 匯出分析結果到 CSV
python analyze_data.py --export
```

---

## 檔案結構速覽

```
form4_curl/
├── main.py              ← 主程式（排程執行）
├── manual_collect.py    ← 手動收集工具
├── analyze_data.py      ← 資料分析工具
├── config.py            ← ⚙️ 配置文件（重要！）
│
├── data_archive/        ← 📊 所有資料儲存在這裡
│   └── 2025-10-24/      ← 每日資料夾
│       ├── insider_trades_20251024.csv
│       └── congress_trades_20251024.csv
│
└── logs/                ← 📝 日誌檔案
    └── tracker.log
```

---

## 快速配置

所有配置在 `config.py`，重要設定：

| 設定項 | 預設值 | 說明 |
|--------|--------|------|
| `DAILY_SCHEDULE_TIME` | `"09:00"` | 每日執行時間 |
| `TIMEZONE` | `"America/New_York"` | 時區 |
| `RUN_ON_STARTUP` | `True` | 啟動時立即執行 |
| `ENABLE_SCHEDULER` | `True` | 啟用排程器 |
| `CONGRESS_SEARCH_DAYS` | `30` | 國會資料追溯天數 |

---

## 故障排除

### 問題 1: 找不到模組

```bash
# 確保在專案根目錄執行
cd /path/to/form4_curl
python main.py
```

### 問題 2: 權限錯誤

```bash
# macOS/Linux 需要執行權限
chmod +x run.sh
```

### 問題 3: 無法創建資料夾

檢查 `config.py` 中的 `DATA_ARCHIVE_DIR` 路徑是否有寫入權限。

### 問題 4: 排程沒有執行

- 確認 `ENABLE_SCHEDULER = True`
- 檢查 `logs/tracker.log` 查看錯誤訊息
- 確認時區設定是否正確

---

## 下一步

✅ 完成快速開始後，建議：

1. 📖 閱讀完整 [README.md](README.md)
2. ⚙️ 根據需求調整 [config.py](config.py)
3. 📊 使用 [analyze_data.py](analyze_data.py) 分析資料
4. 🔧 查看 [example_config.py](example_config.py) 了解更多配置選項

---

## 需要幫助？

- 📋 查看 [README.md](README.md) 完整文檔
- 📝 檢查 `logs/tracker.log` 日誌檔案
- 🐛 提交 Issue

---

**祝使用愉快！** 🎉

