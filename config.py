"""
配置文件 - 低成本美國股票交易追蹤器
Configuration for Insider & Congressional Trade Tracker
"""
import os
from pathlib import Path

# ============= 專案路徑設定 =============
# 專案根目錄
PROJECT_ROOT = Path(__file__).parent.absolute()

# 主結果資料夾路徑
DATA_ARCHIVE_DIR = PROJECT_ROOT / "data_archive"

# ============= 數據來源設定 =============
# SEC Form 4 - 內部人士交易
SEC_BASE_URL = "https://www.sec.gov"
SEC_HEADERS = {
    'User-Agent': 'Stock Tracker turkey039@gmail.com',
    'Accept-Encoding': 'gzip, deflate',
    'Host': 'www.sec.gov'
}

# 國會議員交易 - House Disclosures
HOUSE_DISCLOSURE_URL = "https://disclosures-clerk.house.gov/PublicDisclosure/FinancialDisclosure"
SENATE_DISCLOSURE_URL = "https://efdsearch.senate.gov/search/"

# ============= 排程設定 =============
# 每日執行時間 (24小時制，例如: "09:00" 代表每天早上9點)
DAILY_SCHEDULE_TIME = "09:00"

# 時區設定
TIMEZONE = "America/New_York"  # 美東時間 (紐約證券交易所時區)

# ============= 資料解析設定 =============
# SEC Form 4 詳細解析數量限制（避免過多請求）
SEC_FORM4_DETAIL_LIMIT = 20

# 國會交易資料搜尋範圍 (天數)
CONGRESS_SEARCH_DAYS = 30

# ============= CSV 檔案命名設定 =============
# 檔案名稱模板
INSIDER_CSV_TEMPLATE = "insider_trades_{date}.csv"  # {date} 會被替換成 YYYYMMDD
CONGRESS_CSV_TEMPLATE = "congress_trades_{date}.csv"

# ============= 日誌設定 =============
# 日誌檔案路徑
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "tracker.log"

# 日誌等級 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL = "INFO"

# ============= 請求設定 =============
# HTTP 請求超時時間 (秒)
REQUEST_TIMEOUT = 30

# 請求重試次數
MAX_RETRIES = 2

# 請求間隔時間 (秒) - 避免過於頻繁請求（SEC 要求最小間隔 0.5 秒）
REQUEST_DELAY = 0.5

# ============= 數據處理設定 =============
# CSV 編碼格式
CSV_ENCODING = "utf-8-sig"  # 支援中文，Excel 可正確開啟

# 日期格式
DATE_FORMAT = "%Y-%m-%d"  # YYYY-MM-DD
DATE_FORMAT_SHORT = "%Y%m%d"  # YYYYMMDD (用於檔案名稱)

# ============= 功能開關 =============
# 是否啟用自動排程
ENABLE_SCHEDULER = True

# 是否在啟動時立即執行一次
RUN_ON_STARTUP = True

# ============= 數據來源選擇 =============
# 預設要收集的數據來源
# 'both': 同時收集議員和公司高層交易
# 'congress': 只收集議員交易
# 'insider': 只收集公司高層交易
DEFAULT_DATA_SOURCE = 'both'

# 國會數據是否使用模擬資料
USE_MOCK_CONGRESS_DATA = True

