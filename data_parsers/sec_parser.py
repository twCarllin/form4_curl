"""
SEC Form 4 解析器 (改进版)
SEC Form 4 Parser - 基于官方 XML 规范的內部人士交易資料獲取與解析
"""
import requests
import pandas as pd
from datetime import datetime, timedelta
from lxml import etree
import time
import logging
from typing import List, Dict, Optional
import re
import xml.etree.ElementTree as ET

# 導入配置
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    SEC_BASE_URL,
    SEC_HEADERS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    REQUEST_DELAY,
    SEC_FORM4_DETAIL_LIMIT
)

# 設定日誌
logger = logging.getLogger(__name__)

# SEC Form 4 交易代碼對照表 (根據官方文檔)
TRANSACTION_CODES = {
    'P': 'Open Market Purchase',           # 公開市場購買
    'S': 'Open Market Sale',               # 公開市場出售
    'V': 'Transaction Voluntarily Reported', # 自願報告
    'A': 'Grant/Award',                    # 授予/獎勵
    'D': 'Sale Back to Issuer',            # 回售給發行人
    'F': 'Payment of Exercise Price',      # 支付行使價
    'I': 'Discretionary Transaction',      # 自由裁量交易
    'M': 'Exercise of Option',             # 行使期權
    'C': 'Conversion',                     # 轉換
    'E': 'Expiration',                     # 到期
    'H': 'Expiration (Short)',             # 到期（空頭）
    'O': 'Exercise of Out-of-the-Money',   # 行使價外期權
    'X': 'Exercise (In-the-Money)',        # 行使（價內期權）
    'G': 'Gift',                           # 贈與
    'L': 'Small Acquisition',              # 小額收購
    'W': 'Acquisition/Disposition by Will', # 遺囑取得/處置
    'Z': 'Deposit/Withdrawal from Plan',   # 計劃存取
    'J': 'Other',                          # 其他
    'K': 'Equity Swap',                    # 股權互換
    'U': 'Tender of Shares'                # 股份要約
}


class SECForm4Parser:
    """SEC Form 4 解析器類別 (改進版)"""
    
    def __init__(self):
        """初始化 SEC Form 4 解析器"""
        self.session = requests.Session()
        self.session.headers.update(SEC_HEADERS)
    
    def get_recent_form4_filings(self, days: int = 1) -> List[Dict]:
        """
        獲取最近的 Form 4 申報資料 (使用 ATOM Feed)
        
        Args:
            days: 追溯天數，預設為 1 天
            
        Returns:
            List[Dict]: Form 4 申報記錄列表
        """
        logger.info(f"正在獲取最近 {days} 天的 Form 4 申報...")
        
        filings = []
        
        try:
            # 使用 SEC EDGAR ATOM Feed (最可靠的方式)
            url = f"{SEC_BASE_URL}/cgi-bin/browse-edgar"
            params = {
                'action': 'getcurrent',
                'type': '4',
                'company': '',
                'dateb': '',
                'owner': 'include',
                'start': 0,
                'count': 100,
                'output': 'atom'
            }
            
            response = self._make_request(url, params=params)
            
            if response:
                # 解析 ATOM feed
                filings = self._parse_atom_feed(response.text)
                
                # 篩選日期
                end_date = datetime.now()
                start_date = end_date - timedelta(days=days)
                
                filings = [
                    f for f in filings 
                    if 'filing_date' in f and 
                    datetime.strptime(f['filing_date'], '%Y-%m-%d') >= start_date
                ]
                
                logger.info(f"成功獲取 {len(filings)} 筆 Form 4 申報")
            
        except Exception as e:
            logger.error(f"獲取 Form 4 申報時發生錯誤: {str(e)}")
        
        return filings
    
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
            time.sleep(REQUEST_DELAY)  # 避免請求過於頻繁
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
    
    def _parse_atom_feed(self, atom_text: str) -> List[Dict]:
        """
        解析 ATOM feed 格式的 Form 4 資料
        
        Args:
            atom_text: ATOM feed 文本
            
        Returns:
            List[Dict]: 解析後的申報記錄
        """
        filings = []
        
        try:
            # 解析 XML
            root = etree.fromstring(atom_text.encode('utf-8'))
            
            # ATOM namespace
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            # 提取每個 entry
            entries = root.xpath('//atom:entry', namespaces=ns)
            
            for entry in entries:
                try:
                    # 提取基本信息
                    title = entry.xpath('.//atom:title/text()', namespaces=ns)
                    updated = entry.xpath('.//atom:updated/text()', namespaces=ns)
                    link = entry.xpath('.//atom:link[@rel="alternate"]/@href', namespaces=ns)
                    
                    if title and updated:
                        # 解析標題以提取公司名稱和 CIK
                        title_text = title[0]
                        # 格式通常是: "4 - Company Name (CIK)"
                        match = re.search(r'4\s*-\s*(.+?)\s*\((\d+)\)', title_text)
                        
                        company = match.group(1).strip() if match else title_text
                        cik = match.group(2) if match else ''
                        
                        # 解析日期
                        filing_date = updated[0][:10]  # 取 YYYY-MM-DD 部分
                        
                        filing = {
                            'filing_date': filing_date,
                            'company': company,
                            'cik': cik,
                            'form_type': '4',
                            'link': link[0] if link else ''
                        }
                        
                        filings.append(filing)
                        
                except Exception as e:
                    logger.debug(f"解析單筆 entry 時發生錯誤: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"解析 ATOM feed 時發生錯誤: {str(e)}")
        
        return filings
    
    def _extract_form4_xml_link(self, index_url: str) -> Optional[str]:
        """
        從 SEC filing index 页面的 "Document Format Files" 表格中提取 form4.xml 文件链接
        
        Args:
            index_url: Form 4 的 index.htm 页面 URL
            
        Returns:
            str: form4.xml 的完整 URL，失败返回 None
        """
        try:
            # 确保是完整 URL
            if not index_url.startswith('http'):
                index_url = f"{SEC_BASE_URL}{index_url}"
            
            logger.debug(f"正在訪問 index 頁面: {index_url}")
            response = self._make_request(index_url)
            if not response:
                return None
            
            # 解析 HTML
            from lxml import html as lxml_html
            tree = lxml_html.fromstring(response.content)
            
            # 查找 "Document Format Files" 表格中的所有链接
            # 策略：找到包含 "form4.xml" 的链接，但排除 xslF345X05 等展示页面
            all_links = tree.xpath('//a[contains(@href, "form4.xml")]/@href')
            
            # 过滤出真正的 XML 文件（排除 XSL 转换后的展示页面）
            xml_link = None
            for link in all_links:
                # 排除包含 xsl 路径的链接（这些是展示页面）
                if 'xsl' not in link.lower():
                    xml_link = link
                    logger.debug(f"找到原始 XML 链接: {link}")
                    break
                else:
                    logger.debug(f"跳過 XSL 展示頁面: {link}")
            
            if not xml_link:
                logger.warning(f"未找到原始 form4.xml 鏈接: {index_url}")
                return None
            
            # 补全为完整 URL
            if xml_link.startswith('/'):
                return f"{SEC_BASE_URL}{xml_link}"
            elif not xml_link.startswith('http'):
                # 相对于当前目录
                base_path = '/'.join(index_url.split('/')[:-1])
                return f"{base_path}/{xml_link}"
            return xml_link
            
        except Exception as e:
            logger.error(f"提取 form4.xml 鏈接時發生錯誤: {str(e)}")
            return None
    
    def parse_form4_xml(self, xml_url: str) -> List[Dict]:
        """
        解析 Form 4 XML 文件，提取交易細節
        
        Args:
            xml_url: Form 4 XML 文件的完整 URL
            
        Returns:
            List[Dict]: 交易記錄列表
        """
        transactions = []
        
        try:
            logger.debug(f"正在下載 Form 4 XML: {xml_url}")
            
            response = self._make_request(xml_url)
            if not response:
                logger.warning(f"無法下載 XML 文件: {xml_url}")
                return transactions
            
            # 解析 XML
            root = ET.fromstring(response.content)
            
            # 提取報告者資訊
            reporting_owner = self._extract_reporting_owner(root)
            
            # 提取非衍生性證券交易 (Non-Derivative Transactions)
            non_derivative_txns = root.findall('.//nonDerivativeTransaction')
            for txn in non_derivative_txns:
                transaction = self._parse_transaction(txn, reporting_owner, is_derivative=False)
                if transaction:
                    transactions.append(transaction)
            
            # 提取衍生性證券交易 (Derivative Transactions)
            derivative_txns = root.findall('.//derivativeTransaction')
            for txn in derivative_txns:
                transaction = self._parse_transaction(txn, reporting_owner, is_derivative=True)
                if transaction:
                    transactions.append(transaction)
            
            if transactions:
                logger.info(f"成功解析 {len(transactions)} 筆交易")
            
        except Exception as e:
            logger.error(f"解析 Form 4 XML 時發生錯誤: {str(e)}")
        
        return transactions
    
    def _extract_reporting_owner(self, root: ET.Element) -> Dict:
        """提取報告者資訊"""
        owner_info = {}
        
        try:
            owner = root.find('.//reportingOwner')
            if owner is not None:
                # 報告者姓名
                name_elem = owner.find('.//rptOwnerName')
                if name_elem is not None:
                    owner_info['name'] = name_elem.text or ''
                
                # 關係 (是否為董事、高管等)
                relationship = owner.find('.//reportingOwnerRelationship')
                if relationship is not None:
                    is_director_elem = relationship.find('.//isDirector')
                    is_officer_elem = relationship.find('.//isOfficer')
                    is_ten_pct_elem = relationship.find('.//isTenPercentOwner')
                    
                    owner_info['is_director'] = is_director_elem.text == '1' if is_director_elem is not None else False
                    owner_info['is_officer'] = is_officer_elem.text == '1' if is_officer_elem is not None else False
                    owner_info['is_ten_percent_owner'] = is_ten_pct_elem.text == '1' if is_ten_pct_elem is not None else False
                    
                    # 職位
                    title_elem = relationship.find('.//officerTitle')
                    owner_info['title'] = title_elem.text if title_elem is not None and title_elem.text else ''
        
        except Exception as e:
            logger.debug(f"提取報告者資訊時發生錯誤: {str(e)}")
        
        return owner_info
    
    def _parse_transaction(self, txn_elem: ET.Element, owner_info: Dict, is_derivative: bool = False) -> Optional[Dict]:
        """解析單筆交易"""
        try:
            transaction = {}
            transaction.update(owner_info)
            transaction['is_derivative'] = is_derivative
            
            # 證券標題
            security_title = txn_elem.find('.//securityTitle/value')
            transaction['security_title'] = security_title.text if security_title is not None else ''
            
            # 交易日期
            txn_date = txn_elem.find('.//transactionDate/value')
            transaction['transaction_date'] = txn_date.text if txn_date is not None else ''
            
            # 交易代碼
            txn_code = txn_elem.find('.//transactionCoding/transactionCode')
            code = txn_code.text if txn_code is not None else ''
            transaction['transaction_code'] = code
            transaction['transaction_type'] = TRANSACTION_CODES.get(code, f'Unknown ({code})')
            
            # 股數
            shares = txn_elem.find('.//transactionAmounts/transactionShares/value')
            transaction['shares'] = float(shares.text) if shares is not None and shares.text else 0.0
            
            # 價格
            price = txn_elem.find('.//transactionAmounts/transactionPricePerShare/value')
            transaction['price_per_share'] = float(price.text) if price is not None and price.text else 0.0
            
            # 交易後持股
            shares_owned = txn_elem.find('.//postTransactionAmounts/sharesOwnedFollowingTransaction/value')
            transaction['shares_owned_after'] = float(shares_owned.text) if shares_owned is not None and shares_owned.text else 0.0
            
            # 直接/間接持股
            ownership = txn_elem.find('.//ownershipNature/directOrIndirectOwnership/value')
            transaction['ownership_type'] = ownership.text if ownership is not None else 'D'  # D=Direct, I=Indirect
            
            # 計算交易總額
            transaction['transaction_value'] = transaction['shares'] * transaction['price_per_share']
            
            return transaction
            
        except Exception as e:
            logger.debug(f"解析交易時發生錯誤: {str(e)}")
            return None
    
    def get_insider_trades(self, days: int = 1) -> pd.DataFrame:
        """
        獲取內部人士交易資料並轉換為 DataFrame
        
        Args:
            days: 追溯天數
            
        Returns:
            pd.DataFrame: 內部人士交易資料
        """
        logger.info("開始獲取內部人士交易資料...")
        
        # 獲取最近的申報
        filings = self.get_recent_form4_filings(days)
        
        all_trades = []
        
        # 解析詳細交易資訊 (限制數量以避免過多請求)
        limit = min(len(filings), SEC_FORM4_DETAIL_LIMIT)
        logger.info(f"將解析前 {limit} 筆 Form 4 的詳細資訊...")
        
        for i, filing in enumerate(filings[:limit]):
            try:
                index_url = filing.get('link', '')
                
                if not index_url:
                    logger.debug(f"跳過無 link 的申報: {filing.get('company', '')}")
                    continue
                
                logger.debug(f"處理 {i+1}/{limit}: {filing.get('company', '')}")
                
                # 步骤 1: 从 index.htm 页面提取 form4.xml 链接
                xml_url = self._extract_form4_xml_link(index_url)
                if not xml_url:
                    logger.warning(f"無法找到 form4.xml: {filing.get('company', '')}")
                    # 如果無法解析詳細資訊，至少保留基本資訊
                    trade = {
                        'Filing Date': filing.get('filing_date', ''),
                        'Company': filing.get('company', ''),
                        'CIK': filing.get('cik', ''),
                        'Link': index_url
                    }
                    all_trades.append(trade)
                    continue
                
                # 步骤 2: 解析 form4.xml
                transactions = self.parse_form4_xml(xml_url)
                
                if transactions:
                    for txn in transactions:
                        trade = {
                            'Filing Date': filing.get('filing_date', ''),
                            'Transaction Date': txn.get('transaction_date', ''),
                            'Company': filing.get('company', ''),
                            'CIK': filing.get('cik', ''),
                            'Insider Name': txn.get('name', ''),
                            'Title': txn.get('title', ''),
                            'Is Director': txn.get('is_director', False),
                            'Is Officer': txn.get('is_officer', False),
                            'Security': txn.get('security_title', ''),
                            'Transaction Code': txn.get('transaction_code', ''),
                            'Transaction Type': txn.get('transaction_type', ''),
                            'Shares': txn.get('shares', 0),
                            'Price per Share': txn.get('price_per_share', 0),
                            'Transaction Value': txn.get('transaction_value', 0),
                            'Shares Owned After': txn.get('shares_owned_after', 0),
                            'Ownership': txn.get('ownership_type', ''),
                            'Is Derivative': txn.get('is_derivative', False),
                            'Link': index_url
                        }
                        all_trades.append(trade)
                else:
                    # 如果無法解析詳細資訊，至少保留基本資訊
                    trade = {
                        'Filing Date': filing.get('filing_date', ''),
                        'Company': filing.get('company', ''),
                        'CIK': filing.get('cik', ''),
                        'Link': index_url
                    }
                    all_trades.append(trade)
                    
            except Exception as e:
                logger.error(f"處理申報時發生錯誤: {str(e)}")
                continue
        
        # 轉換為 DataFrame
        df = pd.DataFrame(all_trades)
        
        if df.empty:
            logger.warning("未獲取到任何內部人士交易資料")
            # 返回帶有欄位的空 DataFrame
            df = pd.DataFrame(columns=[
                'Filing Date', 'Transaction Date', 'Company', 'CIK',
                'Insider Name', 'Title', 'Is Director', 'Is Officer',
                'Security', 'Transaction Code', 'Transaction Type',
                'Shares', 'Price per Share', 'Transaction Value',
                'Shares Owned After', 'Ownership', 'Is Derivative', 'Link'
            ])
        else:
            logger.info(f"成功獲取 {len(df)} 筆內部人士交易記錄")
        
        return df


def get_insider_trades(days: int = 1) -> pd.DataFrame:
    """
    便捷函式：獲取內部人士交易資料
    
    Args:
        days: 追溯天數
        
    Returns:
        pd.DataFrame: 內部人士交易資料
    """
    parser = SECForm4Parser()
    return parser.get_insider_trades(days)


if __name__ == "__main__":
    # 測試代碼
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=== 測試 SEC Form 4 解析器 (改進版) ===\n")
    
    # 測試獲取最近 1 天的交易
    df = get_insider_trades(days=1)
    
    print(f"\n獲取到 {len(df)} 筆記錄")
    print("\n前 5 筆資料預覽:")
    print(df.head())
    
    if not df.empty:
        print("\n資料欄位:")
        print(df.columns.tolist())
        print("\n交易類型統計:")
        if 'Transaction Type' in df.columns:
            print(df['Transaction Type'].value_counts())
