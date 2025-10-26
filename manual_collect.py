"""
手動資料收集工具
Manual Data Collection Tool - 手動執行資料收集，不使用排程器
"""
import argparse
import logging
from datetime import datetime, timedelta

from config import LOG_LEVEL, DEFAULT_DATA_SOURCE, USE_MOCK_CONGRESS_DATA
from data_parsers.sec_parser import get_insider_trades
from data_parsers.congress_parser import get_congress_trades
from utils.file_handler import save_daily_results
import pandas as pd

# 設定日誌
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def collect_for_date(
    target_date: datetime,
    days_back: int = 1,
    use_mock: bool = True,
    source: str = 'both'
):
    """
    為指定日期收集交易資料
    
    Args:
        target_date: 目標日期
        days_back: SEC 資料回溯天數
        use_mock: 是否使用模擬國會資料
        source: 數據來源 ('both', 'insider', 'congress')
    """
    logger.info("=" * 70)
    logger.info(f"手動收集交易資料 - 目標日期: {target_date.strftime('%Y-%m-%d')}")
    logger.info(f"數據來源: {source}")
    logger.info("=" * 70)
    
    try:
        insider_df = None
        congress_df = None
        
        # 根據 source 參數決定收集哪些數據
        if source in ['both', 'insider']:
            # 獲取內部人士交易
            logger.info(f"\n[SEC Form 4] 獲取公司高層交易資料 (回溯 {days_back} 天)...")
            try:
                insider_df = get_insider_trades(days=days_back)
                logger.info(f"✓ 獲取 {len(insider_df)} 筆內部人士交易")
            except Exception as e:
                logger.error(f"✗ 獲取內部人士交易失敗: {str(e)}")
                insider_df = pd.DataFrame()
        else:
            logger.info("\n⊘ 跳過公司高層交易收集")
        
        if source in ['both', 'congress']:
            # 獲取國會議員交易
            logger.info(f"\n[Congress] 獲取國會議員交易資料 (模擬模式: {use_mock})...")
            try:
                congress_df = get_congress_trades(days=7, use_mock=use_mock)
                logger.info(f"✓ 獲取 {len(congress_df)} 筆國會議員交易")
            except Exception as e:
                logger.error(f"✗ 獲取國會議員交易失敗: {str(e)}")
                congress_df = pd.DataFrame()
        else:
            logger.info("\n⊘ 跳過國會議員交易收集")
        
        # 儲存資料
        logger.info(f"\n[儲存] 儲存資料到 {target_date.strftime('%Y-%m-%d')} 資料夾...")
        result = save_daily_results(insider_df, congress_df, date=target_date)
        
        if result['success']:
            logger.info(f"✓ 儲存成功!")
            logger.info(f"  資料夾: {result['folder']}")
            
            if not result['insider_trades']['skipped']:
                logger.info(f"  內部人士交易: {result['insider_trades']['count']} 筆")
            else:
                logger.info(f"  內部人士交易: 已跳過")
                
            if not result['congress_trades']['skipped']:
                logger.info(f"  國會議員交易: {result['congress_trades']['count']} 筆")
            else:
                logger.info(f"  國會議員交易: 已跳過")
        else:
            logger.error(f"✗ 儲存失敗: {result.get('message', '未知錯誤')}")
        
        logger.info("\n" + "=" * 70)
        logger.info("資料收集完成!")
        logger.info("=" * 70)
        
    except Exception as e:
        logger.error(f"收集資料時發生錯誤: {str(e)}", exc_info=True)


def main():
    """主函式"""
    parser = argparse.ArgumentParser(
        description='手動收集交易資料',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例用法:
  
  # 收集今天的資料（兩種來源都收集）
  python manual_collect.py
  
  # 只收集公司高層交易
  python manual_collect.py --source insider
  
  # 只收集國會議員交易
  python manual_collect.py --source congress
  
  # 收集指定日期的資料
  python manual_collect.py --date 2025-10-20
  
  # 收集多個日期的資料（往回推 7 天）
  python manual_collect.py --days 7
  
  # 收集資料時回溯更多天的 SEC 資料
  python manual_collect.py --sec-days 3 --source insider
  
  # 使用真實國會資料（需實作爬取邏輯）
  python manual_collect.py --real-congress --source congress
        """
    )
    
    parser.add_argument(
        '--source',
        type=str,
        choices=['both', 'insider', 'congress'],
        default=DEFAULT_DATA_SOURCE,
        help='數據來源: both(兩者都收集), insider(只收集公司高層), congress(只收集議員) (預設: %(default)s)'
    )
    
    parser.add_argument(
        '--date',
        type=str,
        help='指定收集日期 (格式: YYYY-MM-DD)，預設為今天'
    )
    
    parser.add_argument(
        '--days',
        type=int,
        default=1,
        help='往回推幾天收集資料 (預設: 1，僅今天)'
    )
    
    parser.add_argument(
        '--sec-days',
        type=int,
        default=1,
        help='SEC 資料回溯天數 (預設: 1)'
    )
    
    parser.add_argument(
        '--real-congress',
        action='store_true',
        help='使用真實國會資料而非模擬資料'
    )
    
    args = parser.parse_args()
    
    # 解析目標日期
    if args.date:
        try:
            target_date = datetime.strptime(args.date, '%Y-%m-%d')
        except ValueError:
            logger.error("日期格式錯誤，請使用 YYYY-MM-DD 格式")
            return
    else:
        target_date = datetime.now()
    
    # 收集多天資料
    for i in range(args.days):
        current_date = target_date - timedelta(days=i)
        
        if args.days > 1:
            logger.info(f"\n{'=' * 70}")
            logger.info(f"處理第 {i + 1}/{args.days} 天: {current_date.strftime('%Y-%m-%d')}")
            logger.info(f"{'=' * 70}\n")
        
        collect_for_date(
            current_date,
            days_back=args.sec_days,
            use_mock=not args.real_congress,
            source=args.source
        )
        
        if args.days > 1 and i < args.days - 1:
            logger.info("\n等待 2 秒後繼續...")
            import time
            time.sleep(2)
    
    logger.info("\n所有資料收集完成!")


if __name__ == "__main__":
    main()

