#!/bin/bash
# 低成本美國股票交易追蹤器 - 快速啟動腳本

echo "======================================"
echo "美國股票交易追蹤器"
echo "Insider & Congressional Trade Tracker"
echo "======================================"
echo ""

# 檢查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python 版本: $python_version"

# 檢查虛擬環境
if [ ! -d "venv" ]; then
    echo ""
    echo "⚠️  未找到虛擬環境，正在創建..."
    python3 -m venv venv
    echo "✓ 虛擬環境已創建"
fi

# 啟動虛擬環境
echo ""
echo "正在啟動虛擬環境..."
source venv/bin/activate

# 安裝依賴
echo ""
echo "正在檢查並安裝依賴套件..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo ""
echo "✓ 所有依賴已安裝完成"
echo ""
echo "======================================"
echo "正在啟動交易追蹤器..."
echo "======================================"
echo ""

# 執行主程式
python3 main.py

# 如果程式異常退出
if [ $? -ne 0 ]; then
    echo ""
    echo "⚠️  程式執行時發生錯誤"
    echo "請檢查 logs/tracker.log 查看詳細資訊"
fi

