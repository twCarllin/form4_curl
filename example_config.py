"""
配置文件範例
Example Configuration

這是一個配置範例檔案，展示如何自訂各項設定。
實際使用時請直接修改 config.py
"""

# ============= 基本設定範例 =============

# 範例 1: 更改執行時間為每天下午 3 點
DAILY_SCHEDULE_TIME = "15:00"

# 範例 2: 更改為台北時區
TIMEZONE = "Asia/Taipei"

# 範例 3: 啟動時不立即執行
RUN_ON_STARTUP = False

# 範例 4: 停用自動排程（僅手動執行）
ENABLE_SCHEDULER = False

# ============= 進階設定範例 =============

# 範例 5: 自訂資料儲存路徑
from pathlib import Path
DATA_ARCHIVE_DIR = Path("/Users/username/Documents/StockData")

# 範例 6: 減少請求頻率（更保守）
REQUEST_DELAY = 5  # 秒
MAX_RETRIES = 2

# 範例 7: 增加國會交易搜尋範圍
CONGRESS_SEARCH_DAYS = 90  # 追溯 90 天

# 範例 8: 更改日誌等級為除錯模式
LOG_LEVEL = "DEBUG"

# 範例 9: 自訂檔案命名格式
INSIDER_CSV_TEMPLATE = "sec_form4_{date}.csv"
CONGRESS_CSV_TEMPLATE = "congress_disclosure_{date}.csv"

# 範例 10: 使用不同的日期格式（資料夾名稱）
DATE_FORMAT = "%Y%m%d"  # 20251024 而不是 2025-10-24

# ============= 使用說明 =============
"""
1. 將需要的設定複製到 config.py 中
2. 根據需求調整參數值
3. 重新啟動程式以套用新設定

注意：
- 修改時區後，請確認排程時間是否正確
- 更改路徑後，請確保目錄有寫入權限
- 增加請求延遲可減少被封鎖的風險
"""

