"""
低成本美國股票交易追蹤器 - 主程序
Insider & Congressional Trade Tracker - Main Entry Point

每日追蹤並儲存美國國會議員和公司高層的股票交易資訊
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
import time

# APScheduler 用於排程
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# 導入專案模組
from config import (
    LOG_DIR,
    LOG_FILE,
    LOG_LEVEL,
    DAILY_SCHEDULE_TIME,
    TIMEZONE,
    ENABLE_SCHEDULER,
    RUN_ON_STARTUP,
    VERBOSE,
    DEFAULT_DATA_SOURCE,
    USE_MOCK_CONGRESS_DATA
)
from data_parsers.sec_parser import get_insider_trades
from data_parsers.congress_parser import get_congress_trades
from utils.file_handler import save_daily_results

# 設定日誌系統
def setup_logging():
    """設定日誌系統"""
    # 確保 log 目錄存在
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    # 日誌格式
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # 設定 root logger
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=log_format,
        datefmt=date_format,
        handlers=[
            # 輸出到檔案
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
            # 輸出到終端
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # 設定第三方套件的日誌等級
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('apscheduler').setLevel(logging.INFO)
    
    logger = logging.getLogger(__name__)
    logger.info("=" * 70)
    logger.info("低成本美國股票交易追蹤器已啟動")
    logger.info(f"日誌檔案: {LOG_FILE}")
    logger.info("=" * 70)


# 主要數據收集函式
def collect_and_save_trades(source: str = None):
    """
    收集並儲存交易資料的主要函式
    
    Args:
        source: 數據來源 ('both', 'insider', 'congress')，None 則使用配置預設值
    
    執行流程：
    1. 獲取 SEC Form 4 內部人士交易資料（如果需要）
    2. 獲取國會議員交易資料（如果需要）
    3. 儲存到當日資料夾
    """
    logger = logging.getLogger(__name__)
    
    if source is None:
        source = DEFAULT_DATA_SOURCE
    
    try:
        logger.info("\n" + "=" * 70)
        logger.info(f"開始執行每日交易資料收集任務 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"數據來源: {source}")
        logger.info("=" * 70)
        
        insider_df = None
        congress_df = None
        
        # ===== 步驟 1: 獲取內部人士交易資料 =====
        if source in ['both', 'insider']:
            logger.info("\n[SEC Form 4] 正在獲取公司高層交易資料...")
            start_time = time.time()
            
            try:
                insider_df = get_insider_trades(days=1)
                elapsed = time.time() - start_time
                logger.info(f"✓ 內部人士交易資料獲取完成: {len(insider_df)} 筆 (耗時 {elapsed:.2f} 秒)")
            except Exception as e:
                logger.error(f"✗ 獲取內部人士交易資料失敗: {str(e)}")
                # 創建空 DataFrame 以繼續執行
                import pandas as pd
                insider_df = pd.DataFrame()
        else:
            logger.info("\n⊘ 跳過公司高層交易收集")
        
        # ===== 步驟 2: 獲取國會議員交易資料 =====
        if source in ['both', 'congress']:
            logger.info("\n[Congress] 正在獲取國會議員交易資料...")
            start_time = time.time()
            
            try:
                congress_df = get_congress_trades(days=7, use_mock=USE_MOCK_CONGRESS_DATA)
                elapsed = time.time() - start_time
                logger.info(f"✓ 國會議員交易資料獲取完成: {len(congress_df)} 筆 (耗時 {elapsed:.2f} 秒)")
            except Exception as e:
                logger.error(f"✗ 獲取國會議員交易資料失敗: {str(e)}")
                import pandas as pd
                congress_df = pd.DataFrame()
        else:
            logger.info("\n⊘ 跳過國會議員交易收集")
        
        # ===== 步驟 3: 儲存資料到當日資料夾 =====
        logger.info("\n[儲存] 正在儲存資料到每日資料夾...")
        start_time = time.time()
        
        try:
            result = save_daily_results(insider_df, congress_df)
            elapsed = time.time() - start_time
            
            if result['success']:
                logger.info(f"✓ 資料儲存成功 (耗時 {elapsed:.2f} 秒)")
                logger.info(f"  日期: {result['date']}")
                logger.info(f"  資料夾: {result['folder']}")
                
                if not result['insider_trades']['skipped']:
                    logger.info(f"  內部人士交易: {result['insider_trades']['count']} 筆")
                    logger.info(f"  檔案: {result['insider_trades']['path']}")
                else:
                    logger.info(f"  內部人士交易: 已跳過")
                
                if not result['congress_trades']['skipped']:
                    logger.info(f"  國會議員交易: {result['congress_trades']['count']} 筆")
                    logger.info(f"  檔案: {result['congress_trades']['path']}")
                else:
                    logger.info(f"  國會議員交易: 已跳過")
            else:
                logger.error(f"✗ 資料儲存失敗: {result.get('message', '未知錯誤')}")
        except Exception as e:
            logger.error(f"✗ 儲存資料時發生錯誤: {str(e)}")
        
        # ===== 完成 =====
        logger.info("\n" + "=" * 70)
        logger.info(f"每日交易資料收集任務完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 70 + "\n")
        
    except Exception as e:
        logger.error(f"執行任務時發生未預期的錯誤: {str(e)}", exc_info=True)


# 排程任務設定
def setup_scheduler():
    """
    設定並啟動定時任務排程器
    
    使用 APScheduler 排程每日執行
    """
    logger = logging.getLogger(__name__)
    
    # 創建 BlockingScheduler
    scheduler = BlockingScheduler(timezone=TIMEZONE)
    
    # 解析排程時間
    hour, minute = map(int, DAILY_SCHEDULE_TIME.split(':'))
    
    # 添加每日任務
    scheduler.add_job(
        collect_and_save_trades,
        trigger=CronTrigger(
            hour=hour,
            minute=minute,
            timezone=pytz.timezone(TIMEZONE)
        ),
        id='daily_trade_collection',
        name='每日交易資料收集',
        replace_existing=True
    )
    
    logger.info(f"\n排程設定完成:")
    logger.info(f"  執行時間: 每天 {DAILY_SCHEDULE_TIME} ({TIMEZONE})")
    logger.info(f"  任務名稱: 每日交易資料收集")
    
    # 顯示下次執行時間
    next_run = scheduler.get_jobs()[0].next_run_time
    logger.info(f"  下次執行: {next_run.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    
    return scheduler


# 主函式
def main():
    """主函式 - 程式入口點"""
    # 設定日誌
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # 如果啟用立即執行，先執行一次
        if RUN_ON_STARTUP:
            logger.info("\n啟動時立即執行模式已啟用")
            logger.info("正在執行首次資料收集...\n")
            collect_and_save_trades()
        
        # 如果啟用排程器
        if ENABLE_SCHEDULER:
            logger.info("\n" + "=" * 70)
            logger.info("啟動定時排程器...")
            logger.info("=" * 70)
            
            # 設定並啟動排程器
            scheduler = setup_scheduler()
            
            logger.info("\n排程器正在運行中...")
            logger.info("按 Ctrl+C 可停止程式\n")
            
            # 開始排程（這會阻塞主線程）
            try:
                scheduler.start()
            except (KeyboardInterrupt, SystemExit):
                logger.info("\n接收到停止信號，正在關閉排程器...")
                scheduler.shutdown()
                logger.info("排程器已關閉，程式結束")
        else:
            logger.info("\n排程器已停用，僅執行一次後結束")
            if not RUN_ON_STARTUP:
                # 如果沒有啟用立即執行，在這裡執行一次
                collect_and_save_trades()
    
    except Exception as e:
        logger.error(f"程式執行時發生錯誤: {str(e)}", exc_info=True)
        sys.exit(1)


# 程式入口
if __name__ == "__main__":
    main()

