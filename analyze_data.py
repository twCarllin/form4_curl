"""
資料分析工具
Data Analysis Tool - 分析歷史交易資料
"""
import pandas as pd
from pathlib import Path
from datetime import datetime
import argparse
import logging

from config import DATA_ARCHIVE_DIR, DATE_FORMAT
from utils.file_handler import FileHandler

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TradeAnalyzer:
    """交易資料分析器"""
    
    def __init__(self, data_dir: Path = DATA_ARCHIVE_DIR):
        """初始化分析器"""
        self.data_dir = data_dir
        self.file_handler = FileHandler(data_dir)
    
    def load_all_insider_trades(self) -> pd.DataFrame:
        """載入所有內部人士交易資料"""
        all_data = []
        folders = self.file_handler.get_all_daily_folders()
        
        logger.info(f"正在載入 {len(folders)} 個資料夾的內部人士交易資料...")
        
        for folder in folders:
            csv_files = list(folder.glob("insider_trades_*.csv"))
            if csv_files:
                try:
                    df = pd.read_csv(csv_files[0])
                    df['data_date'] = folder.name  # 添加資料日期欄位
                    all_data.append(df)
                except Exception as e:
                    logger.warning(f"載入 {csv_files[0]} 失敗: {str(e)}")
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            logger.info(f"成功載入 {len(combined_df)} 筆內部人士交易記錄")
            return combined_df
        else:
            logger.warning("未找到任何內部人士交易資料")
            return pd.DataFrame()
    
    def load_all_congress_trades(self) -> pd.DataFrame:
        """載入所有國會議員交易資料"""
        all_data = []
        folders = self.file_handler.get_all_daily_folders()
        
        logger.info(f"正在載入 {len(folders)} 個資料夾的國會議員交易資料...")
        
        for folder in folders:
            csv_files = list(folder.glob("congress_trades_*.csv"))
            if csv_files:
                try:
                    df = pd.read_csv(csv_files[0])
                    df['data_date'] = folder.name
                    all_data.append(df)
                except Exception as e:
                    logger.warning(f"載入 {csv_files[0]} 失敗: {str(e)}")
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            logger.info(f"成功載入 {len(combined_df)} 筆國會議員交易記錄")
            return combined_df
        else:
            logger.warning("未找到任何國會議員交易資料")
            return pd.DataFrame()
    
    def analyze_congress_top_stocks(self, df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
        """分析國會議員最常交易的股票"""
        if df.empty:
            return pd.DataFrame()
        
        top_stocks = df['ticker'].value_counts().head(top_n)
        
        result = pd.DataFrame({
            'Ticker': top_stocks.index,
            'Trade Count': top_stocks.values
        })
        
        return result
    
    def analyze_congress_by_member(self, df: pd.DataFrame) -> pd.DataFrame:
        """分析各議員的交易統計"""
        if df.empty:
            return pd.DataFrame()
        
        stats = df.groupby('member').agg({
            'ticker': 'count',
            'transaction_type': lambda x: x.value_counts().to_dict()
        }).rename(columns={'ticker': 'total_trades'})
        
        return stats.sort_values('total_trades', ascending=False)
    
    def analyze_congress_by_date(self, df: pd.DataFrame) -> pd.DataFrame:
        """分析交易時間趨勢"""
        if df.empty or 'transaction_date' not in df.columns:
            return pd.DataFrame()
        
        df['transaction_date'] = pd.to_datetime(df['transaction_date'], errors='coerce')
        daily_trades = df.groupby(df['transaction_date'].dt.date).size()
        
        result = pd.DataFrame({
            'Date': daily_trades.index,
            'Trade Count': daily_trades.values
        })
        
        return result.sort_values('Date')
    
    def generate_summary_report(self) -> dict:
        """生成完整的摘要報告"""
        logger.info("正在生成摘要報告...")
        
        # 載入所有資料
        insider_df = self.load_all_insider_trades()
        congress_df = self.load_all_congress_trades()
        
        # 生成報告
        report = {
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'insider_trades': {
                'total_records': len(insider_df),
                'date_range': {
                    'start': insider_df['data_date'].min() if not insider_df.empty else 'N/A',
                    'end': insider_df['data_date'].max() if not insider_df.empty else 'N/A'
                }
            },
            'congress_trades': {
                'total_records': len(congress_df),
                'date_range': {
                    'start': congress_df['data_date'].min() if not congress_df.empty else 'N/A',
                    'end': congress_df['data_date'].max() if not congress_df.empty else 'N/A'
                },
                'top_stocks': self.analyze_congress_top_stocks(congress_df, 10).to_dict('records') if not congress_df.empty else [],
                'total_members': congress_df['member'].nunique() if not congress_df.empty else 0,
                'total_tickers': congress_df['ticker'].nunique() if not congress_df.empty else 0
            }
        }
        
        return report
    
    def print_report(self, report: dict):
        """列印報告"""
        print("\n" + "=" * 70)
        print("交易資料分析報告")
        print("=" * 70)
        print(f"\n生成時間: {report['generated_at']}")
        
        print("\n【內部人士交易】")
        print(f"  總記錄數: {report['insider_trades']['total_records']}")
        print(f"  資料範圍: {report['insider_trades']['date_range']['start']} ~ {report['insider_trades']['date_range']['end']}")
        
        print("\n【國會議員交易】")
        print(f"  總記錄數: {report['congress_trades']['total_records']}")
        print(f"  資料範圍: {report['congress_trades']['date_range']['start']} ~ {report['congress_trades']['date_range']['end']}")
        print(f"  涉及議員數: {report['congress_trades']['total_members']}")
        print(f"  涉及股票數: {report['congress_trades']['total_tickers']}")
        
        if report['congress_trades']['top_stocks']:
            print("\n【最熱門交易股票 (國會)】")
            for i, stock in enumerate(report['congress_trades']['top_stocks'], 1):
                print(f"  {i}. {stock['Ticker']}: {stock['Trade Count']} 筆交易")
        
        print("\n" + "=" * 70 + "\n")


def main():
    """主函式"""
    parser = argparse.ArgumentParser(description='分析交易資料')
    parser.add_argument(
        '--export',
        action='store_true',
        help='匯出分析結果到 CSV'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='analysis_results',
        help='匯出目錄 (預設: analysis_results)'
    )
    
    args = parser.parse_args()
    
    # 創建分析器
    analyzer = TradeAnalyzer()
    
    # 生成報告
    report = analyzer.generate_summary_report()
    analyzer.print_report(report)
    
    # 如果需要匯出
    if args.export:
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"正在匯出分析結果到 {output_dir}...")
        
        # 載入資料
        congress_df = analyzer.load_all_congress_trades()
        
        if not congress_df.empty:
            # 匯出各種分析結果
            top_stocks = analyzer.analyze_congress_top_stocks(congress_df, 20)
            top_stocks.to_csv(output_dir / 'top_stocks.csv', index=False, encoding='utf-8-sig')
            logger.info(f"✓ 已匯出: {output_dir / 'top_stocks.csv'}")
            
            member_stats = analyzer.analyze_congress_by_member(congress_df)
            member_stats.to_csv(output_dir / 'member_stats.csv', encoding='utf-8-sig')
            logger.info(f"✓ 已匯出: {output_dir / 'member_stats.csv'}")
            
            date_trends = analyzer.analyze_congress_by_date(congress_df)
            if not date_trends.empty:
                date_trends.to_csv(output_dir / 'date_trends.csv', index=False, encoding='utf-8-sig')
                logger.info(f"✓ 已匯出: {output_dir / 'date_trends.csv'}")
        
        logger.info("分析結果匯出完成！")


if __name__ == "__main__":
    main()

