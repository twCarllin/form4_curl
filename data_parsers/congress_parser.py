"""
國會議員交易解析器
Congressional Trade Parser - 國會議員股票交易資料獲取與解析
"""
import requests
import pandas as pd
from datetime import datetime, timedelta
from lxml import html
import time
import logging
from typing import List, Dict, Optional
import json
import re

# 導入配置
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    HOUSE_DISCLOSURE_URL,
    SENATE_DISCLOSURE_URL,
    SEC_HEADERS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    REQUEST_DELAY,
    CONGRESS_SEARCH_DAYS
)

# 設定日誌
logger = logging.getLogger(__name__)


class CongressTradeParser:
    """國會議員交易解析器類別"""
    
    def __init__(self):
        """初始化國會議員交易解析器"""
        self.session = requests.Session()
        self.session.headers.update(SEC_HEADERS)
    
    def _make_request(self, url: str, params: Optional[Dict] = None, retries: int = 0) -> Optional[requests.Response]:
        """
        發送 HTTP 請求（含重試機制）
        
        Args:
            url: 請求 URL
            params: 請求參數
            retries: 當前重試次數
            
        Returns:
            Response: 回應物件，若失敗則返回 None
        """
        try:
            time.sleep(REQUEST_DELAY)
            response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response
            
        except requests.exceptions.RequestException as e:
            if retries < MAX_RETRIES:
                logger.warning(f"請求失敗，正在重試 ({retries + 1}/{MAX_RETRIES}): {str(e)}")
                time.sleep(REQUEST_DELAY * 2)
                return self._make_request(url, params, retries + 1)
            else:
                logger.error(f"請求失敗，已達最大重試次數: {str(e)}")
                return None
    
    def get_house_trades(self, days: int = CONGRESS_SEARCH_DAYS) -> List[Dict]:
        """
        獲取眾議院議員交易資料
        
        Args:
            days: 追溯天數
            
        Returns:
            List[Dict]: 交易記錄列表
        """
        logger.info(f"正在獲取眾議院最近 {days} 天的交易資料...")
        
        trades = []
        
        try:
            # 眾議院公開資料通常在 House Clerk 網站
            # 這裡提供基本的解析框架
            
            # 注意：眾議院網站可能需要更複雜的爬取邏輯
            # 可以使用公開的 API 或第三方整合服務
            
            # 模擬資料結構（實際應用需要真實爬取）
            logger.info("注意：眾議院資料需要更複雜的解析邏輯")
            
            # 可以使用像 quiverquant.com 這類整合服務的 API
            # 或者解析 House Clerk 的 PDF 文件
            
        except Exception as e:
            logger.error(f"獲取眾議院交易時發生錯誤: {str(e)}")
        
        return trades
    
    def get_senate_trades(self, days: int = CONGRESS_SEARCH_DAYS) -> List[Dict]:
        """
        獲取參議院議員交易資料
        
        Args:
            days: 追溯天數
            
        Returns:
            List[Dict]: 交易記錄列表
        """
        logger.info(f"正在獲取參議院最近 {days} 天的交易資料...")
        
        trades = []
        
        try:
            # 參議院電子公開揭露系統 (eFD)
            # 網址：https://efdsearch.senate.gov/
            
            # 注意：參議院網站結構較複雜，可能需要處理 JavaScript
            # 建議使用 Selenium 或其他瀏覽器自動化工具
            
            logger.info("注意：參議院資料需要瀏覽器自動化或 API 支援")
            
        except Exception as e:
            logger.error(f"獲取參議院交易時發生錯誤: {str(e)}")
        
        return trades
    
    def parse_capitol_trades_rss(self) -> List[Dict]:
        """
        解析 Capitol Trades RSS feed（如果可用）
        
        Returns:
            List[Dict]: 交易記錄列表
        """
        trades = []
        
        try:
            # Capitol Trades 等第三方服務提供 RSS feed
            # 這裡提供基本框架
            
            logger.info("嘗試從第三方來源獲取國會交易資料...")
            
            # 可以使用：
            # - Capitol Trades (https://www.capitoltrades.com/)
            # - Quiver Quantitative
            # - Senate Stock Watcher
            
        except Exception as e:
            logger.error(f"解析 RSS feed 時發生錯誤: {str(e)}")
        
        return trades
    
    def get_mock_congress_data(self, days: int = 1) -> List[Dict]:
        """
        生成模擬國會交易資料（用於測試和開發）
        
        Args:
            days: 追溯天數
            
        Returns:
            List[Dict]: 模擬交易記錄
        """
        logger.info("生成模擬國會交易資料...")
        
        mock_data = []
        
        # 模擬一些常見的交易
        congress_members = [
            "Nancy Pelosi",
            "Dan Crenshaw",
            "Tom Malinowski",
            "Josh Gottheimer",
            "French Hill"
        ]
        
        tickers = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "META", "AMZN"]
        transaction_types = ["Purchase", "Sale", "Exchange"]
        amount_ranges = [
            "$1,001 - $15,000",
            "$15,001 - $50,000",
            "$50,001 - $100,000",
            "$100,001 - $250,000",
            "$250,001 - $500,000",
            "$500,001 - $1,000,000"
        ]
        
        base_date = datetime.now()
        
        for i in range(10):  # 生成 10 筆模擬資料
            trade_date = base_date - timedelta(days=i % days)
            
            mock_data.append({
                'disclosure_date': base_date.strftime('%Y-%m-%d'),
                'transaction_date': trade_date.strftime('%Y-%m-%d'),
                'member': congress_members[i % len(congress_members)],
                'chamber': 'House' if i % 2 == 0 else 'Senate',
                'ticker': tickers[i % len(tickers)],
                'asset_description': f"{tickers[i % len(tickers)]} Stock",
                'transaction_type': transaction_types[i % len(transaction_types)],
                'amount': amount_ranges[i % len(amount_ranges)],
                'representative': congress_members[i % len(congress_members)],
                'district': f"CA-{(i % 50) + 1}" if i % 2 == 0 else "N/A"
            })
        
        logger.info(f"已生成 {len(mock_data)} 筆模擬國會交易資料")
        
        return mock_data
    
    def get_congress_trades(self, days: int = CONGRESS_SEARCH_DAYS, use_mock: bool = True) -> pd.DataFrame:
        """
        獲取國會議員交易資料並轉換為 DataFrame
        
        Args:
            days: 追溯天數
            use_mock: 是否使用模擬資料（開發測試用）
            
        Returns:
            pd.DataFrame: 國會議員交易資料
        """
        logger.info("開始獲取國會議員交易資料...")
        
        all_trades = []
        
        if use_mock:
            # 使用模擬資料
            logger.warning("使用模擬資料模式（開發測試）")
            all_trades = self.get_mock_congress_data(days)
        else:
            # 獲取真實資料
            logger.info("嘗試獲取真實國會交易資料...")
            
            # 眾議院交易
            house_trades = self.get_house_trades(days)
            all_trades.extend(house_trades)
            
            # 參議院交易
            senate_trades = self.get_senate_trades(days)
            all_trades.extend(senate_trades)
            
            # 第三方 RSS
            rss_trades = self.parse_capitol_trades_rss()
            all_trades.extend(rss_trades)
        
        # 轉換為 DataFrame
        df = pd.DataFrame(all_trades)
        
        if df.empty:
            logger.warning("未獲取到任何國會交易資料，返回空 DataFrame")
            df = pd.DataFrame(columns=[
                'disclosure_date', 'transaction_date', 'member', 'chamber',
                'ticker', 'asset_description', 'transaction_type', 'amount',
                'representative', 'district'
            ])
        else:
            logger.info(f"成功獲取 {len(df)} 筆國會交易記錄")
        
        return df


def get_congress_trades(days: int = CONGRESS_SEARCH_DAYS, use_mock: bool = True) -> pd.DataFrame:
    """
    便捷函式：獲取國會議員交易資料
    
    Args:
        days: 追溯天數
        use_mock: 是否使用模擬資料
        
    Returns:
        pd.DataFrame: 國會議員交易資料
    """
    parser = CongressTradeParser()
    return parser.get_congress_trades(days, use_mock)


if __name__ == "__main__":
    # 測試代碼
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=== 測試國會交易解析器 ===\n")
    
    # 測試獲取交易資料（使用模擬資料）
    df = get_congress_trades(days=7, use_mock=True)
    
    print(f"\n獲取到 {len(df)} 筆記錄")
    print("\n前 5 筆資料預覽:")
    print(df.head())
    
    if not df.empty:
        print("\n資料欄位:")
        print(df.columns.tolist())
        
        print("\n按議員統計交易次數:")
        print(df['member'].value_counts())

