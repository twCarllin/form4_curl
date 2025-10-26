"""
檔案處理工具模組
File Handler Utilities for Daily Folder Management
"""
import os
import pandas as pd
from datetime import datetime
from pathlib import Path
import logging
from typing import Optional

# 導入配置
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    DATA_ARCHIVE_DIR,
    INSIDER_CSV_TEMPLATE,
    CONGRESS_CSV_TEMPLATE,
    CSV_ENCODING,
    DATE_FORMAT,
    DATE_FORMAT_SHORT
)

# 設定日誌
logger = logging.getLogger(__name__)


class FileHandler:
    """處理每日資料夾創建和 CSV 檔案儲存的類別"""
    
    def __init__(self, base_dir: Optional[Path] = None):
        """
        初始化 FileHandler
        
        Args:
            base_dir: 基礎資料夾路徑，預設使用 config 中的設定
        """
        self.base_dir = base_dir or DATA_ARCHIVE_DIR
        self._ensure_base_dir_exists()
    
    def _ensure_base_dir_exists(self):
        """確保基礎資料夾存在"""
        self.base_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"基礎資料夾已就緒: {self.base_dir}")
    
    def get_daily_folder_path(self, date: Optional[datetime] = None) -> Path:
        """
        獲取當日資料夾路徑（動態生成）
        
        Args:
            date: 指定日期，預設為今天
            
        Returns:
            Path: 當日資料夾路徑，例如 data_archive/2025-10-24/
        """
        if date is None:
            date = datetime.now()
        
        date_str = date.strftime(DATE_FORMAT)  # YYYY-MM-DD
        daily_folder = self.base_dir / date_str
        return daily_folder
    
    def create_daily_folder(self, date: Optional[datetime] = None) -> Path:
        """
        創建當日資料夾
        
        Args:
            date: 指定日期，預設為今天
            
        Returns:
            Path: 創建的資料夾路徑
        """
        daily_folder = self.get_daily_folder_path(date)
        daily_folder.mkdir(parents=True, exist_ok=True)
        logger.info(f"當日資料夾已創建: {daily_folder}")
        return daily_folder
    
    def get_csv_filenames(self, date: Optional[datetime] = None) -> tuple:
        """
        獲取 CSV 檔案名稱
        
        Args:
            date: 指定日期，預設為今天
            
        Returns:
            tuple: (insider_csv_name, congress_csv_name)
        """
        if date is None:
            date = datetime.now()
        
        date_str_short = date.strftime(DATE_FORMAT_SHORT)  # YYYYMMDD
        
        insider_csv = INSIDER_CSV_TEMPLATE.format(date=date_str_short)
        congress_csv = CONGRESS_CSV_TEMPLATE.format(date=date_str_short)
        
        return insider_csv, congress_csv
    
    def save_daily_results(
        self,
        insider_df: Optional[pd.DataFrame] = None,
        congress_df: Optional[pd.DataFrame] = None,
        date: Optional[datetime] = None
    ) -> dict:
        """
        儲存當日交易結果到專屬資料夾
        
        Args:
            insider_df: 內部人士交易資料 DataFrame (None 表示不收集)
            congress_df: 國會議員交易資料 DataFrame (None 表示不收集)
            date: 指定日期，預設為今天
            
        Returns:
            dict: 包含儲存路徑和統計資訊的字典
        """
        if date is None:
            date = datetime.now()
        
        # 創建當日資料夾
        daily_folder = self.create_daily_folder(date)
        
        # 獲取檔案名稱
        insider_csv_name, congress_csv_name = self.get_csv_filenames(date)
        
        # 完整檔案路徑
        insider_csv_path = daily_folder / insider_csv_name
        congress_csv_path = daily_folder / congress_csv_name
        
        # 儲存結果統計
        results = {
            'date': date.strftime(DATE_FORMAT),
            'folder': str(daily_folder),
            'insider_trades': {
                'path': str(insider_csv_path) if insider_df is not None else None,
                'count': len(insider_df) if insider_df is not None else 0,
                'skipped': insider_df is None
            },
            'congress_trades': {
                'path': str(congress_csv_path) if congress_df is not None else None,
                'count': len(congress_df) if congress_df is not None else 0,
                'skipped': congress_df is None
            }
        }
        
        try:
            # 儲存內部人士交易
            if insider_df is not None:
                if not insider_df.empty:
                    insider_df.to_csv(
                        insider_csv_path,
                        index=False,
                        encoding=CSV_ENCODING
                    )
                    logger.info(
                        f"✓ 內部人士交易已儲存: {insider_csv_path} "
                        f"({len(insider_df)} 筆記錄)"
                    )
                else:
                    logger.warning("內部人士交易資料為空，創建空檔案")
                    pd.DataFrame().to_csv(insider_csv_path, index=False, encoding=CSV_ENCODING)
            else:
                logger.info("⊘ 跳過內部人士交易收集")
            
            # 儲存國會議員交易
            if congress_df is not None:
                if not congress_df.empty:
                    congress_df.to_csv(
                        congress_csv_path,
                        index=False,
                        encoding=CSV_ENCODING
                    )
                    logger.info(
                        f"✓ 國會議員交易已儲存: {congress_csv_path} "
                        f"({len(congress_df)} 筆記錄)"
                    )
                else:
                    logger.warning("國會議員交易資料為空，創建空檔案")
                    pd.DataFrame().to_csv(congress_csv_path, index=False, encoding=CSV_ENCODING)
            else:
                logger.info("⊘ 跳過國會議員交易收集")
            
            results['success'] = True
            results['message'] = "所有資料已成功儲存"
            
        except Exception as e:
            logger.error(f"儲存資料時發生錯誤: {str(e)}")
            results['success'] = False
            results['message'] = f"儲存失敗: {str(e)}"
        
        return results
    
    def get_all_daily_folders(self) -> list:
        """
        獲取所有已存在的每日資料夾列表
        
        Returns:
            list: 資料夾路徑列表，按日期排序
        """
        if not self.base_dir.exists():
            return []
        
        folders = [
            f for f in self.base_dir.iterdir()
            if f.is_dir() and self._is_valid_date_folder(f.name)
        ]
        
        return sorted(folders, reverse=True)  # 最新的在前面
    
    def _is_valid_date_folder(self, folder_name: str) -> bool:
        """
        檢查資料夾名稱是否為有效的日期格式 (YYYY-MM-DD)
        
        Args:
            folder_name: 資料夾名稱
            
        Returns:
            bool: 是否為有效日期格式
        """
        try:
            datetime.strptime(folder_name, DATE_FORMAT)
            return True
        except ValueError:
            return False
    
    def load_daily_data(self, date: Optional[datetime] = None) -> tuple:
        """
        載入指定日期的交易資料
        
        Args:
            date: 指定日期，預設為今天
            
        Returns:
            tuple: (insider_df, congress_df)
        """
        daily_folder = self.get_daily_folder_path(date)
        insider_csv_name, congress_csv_name = self.get_csv_filenames(date)
        
        insider_path = daily_folder / insider_csv_name
        congress_path = daily_folder / congress_csv_name
        
        insider_df = pd.DataFrame()
        congress_df = pd.DataFrame()
        
        try:
            if insider_path.exists():
                insider_df = pd.read_csv(insider_path, encoding=CSV_ENCODING)
                logger.info(f"已載入內部人士交易: {len(insider_df)} 筆")
        except Exception as e:
            logger.error(f"載入內部人士交易失敗: {str(e)}")
        
        try:
            if congress_path.exists():
                congress_df = pd.read_csv(congress_path, encoding=CSV_ENCODING)
                logger.info(f"已載入國會議員交易: {len(congress_df)} 筆")
        except Exception as e:
            logger.error(f"載入國會議員交易失敗: {str(e)}")
        
        return insider_df, congress_df


def save_daily_results(
    insider_df: Optional[pd.DataFrame] = None,
    congress_df: Optional[pd.DataFrame] = None,
    date: Optional[datetime] = None
) -> dict:
    """
    便捷函式：儲存當日交易結果
    
    Args:
        insider_df: 內部人士交易資料 (None 表示不收集)
        congress_df: 國會議員交易資料 (None 表示不收集)
        date: 指定日期，預設為今天
        
    Returns:
        dict: 儲存結果資訊
    """
    handler = FileHandler()
    return handler.save_daily_results(insider_df, congress_df, date)


if __name__ == "__main__":
    # 測試代碼
    logging.basicConfig(level=logging.INFO)
    
    # 創建測試資料
    test_insider_df = pd.DataFrame({
        'Date': ['2025-10-24'],
        'Ticker': ['AAPL'],
        'Insider': ['Tim Cook'],
        'Transaction': ['Purchase'],
        'Shares': [1000],
        'Price': [150.00]
    })
    
    test_congress_df = pd.DataFrame({
        'Date': ['2025-10-24'],
        'Member': ['John Doe'],
        'Ticker': ['GOOGL'],
        'Transaction': ['Sale'],
        'Amount': ['$50,001 - $100,000']
    })
    
    # 測試儲存功能
    handler = FileHandler()
    result = handler.save_daily_results(test_insider_df, test_congress_df)
    
    print("\n=== 儲存結果 ===")
    print(f"成功: {result['success']}")
    print(f"日期: {result['date']}")
    print(f"資料夾: {result['folder']}")
    print(f"內部人士交易: {result['insider_trades']['count']} 筆")
    print(f"國會議員交易: {result['congress_trades']['count']} 筆")

