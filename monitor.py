"""
通知公告监测器核心模块
支持 CSS 选择器和正则表达式两种提取方式
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NoticeMonitor:
    """通知公告监测器"""
    
    def __init__(self, config: Dict, state_file: str = None):
        self.name = config.get("name", "未命名监测")
        self.url = config.get("url", "")
        self.extract_type = config.get("type", "js_data")
        self.interval_minutes = config.get("interval_minutes", 360)  # 默认6小时
        
        # 使用 URL 作为状态文件的标识
        if state_file:
            self.state_file = state_file
        else:
            # 用 URL 的 hash 生成状态文件名
            import hashlib
            url_hash = hashlib.md5(self.url.encode()).hexdigest()[:8]
            self.state_file = f".state_{url_hash}.json"
        
        # 从文件加载历史记录
        self.seen_items = self._load_state()
        
        # 请求头（模拟浏览器）
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
    
    def fetch_page(self) -> Optional[str]:
        """获取网页内容"""
        try:
            response = requests.get(
                self.url, 
                headers=self.headers,
                timeout=30
            )
            response.encoding = response.apparent_encoding
            return response.text
        except Exception as e:
            logger.error(f"[{self.name}] 获取页面失败: {e}")
            return None
    
    def parse_js_data(self, html: str) -> List[Dict]:
        """解析嵌入在 JavaScript 中的通知数据（南林高校 CMS 系统）"""
        notices = []

        # 查找 dataList 变量
        match = re.search(r'var\s+dataList\s*=\s*(\[.*?\]);', html, re.DOTALL)
        if not match:
            match = re.search(r'dataList\s*=\s*(\[.*?\]);', html, re.DOTALL)

        if match:
            try:
                data = json.loads(match.group(1))
                if isinstance(data, list) and len(data) > 0:
                    infolist = data[0].get("infolist", [])

                    for item in infolist:
                        title = item.get("title", "")
                        url = item.get("url", "")
                        daytime = item.get("daytime", "")
                        release_time = item.get("releasetime", 0)

                        # 使用 URL 作为唯一标识（hash 值在 Python 中是随机化的，不可靠）
                        item_id = url

                        notice = {
                            "id": item_id,
                            "title": title,
                            "url": url,
                            "time": daytime,
                            "release_time": datetime.fromtimestamp(release_time / 1000).strftime("%Y-%m-%d %H:%M:%S") if release_time else ""
                        }
                        notices.append(notice)
            except json.JSONDecodeError as e:
                logger.error(f"[{self.name}] JSON 解析失败: {e}")

        return notices

    def _load_state(self) -> set:
        """从文件加载已推送的记录"""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return set(data.get('seen_urls', []))
        except Exception as e:
            logger.warning(f"[{self.name}] 加载状态文件失败: {e}")
        return set()
    
    def _save_state(self):
        """保存状态到文件"""
        try:
            data = {'seen_urls': list(self.seen_items)}
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"[{self.name}] 保存状态文件失败: {e}")
    
    def check_new_notices(self) -> List[Dict]:
        """检查是否有新通知"""
        html = self.fetch_page()
        if not html:
            return []

        notices = self.parse_js_data(html)

        # 找出新通知
        new_notices = []
        for notice in notices:
            if notice["id"] not in self.seen_items:
                self.seen_items.add(notice["id"])
                new_notices.append(notice)

        # 保存状态
        self._save_state()

        if new_notices:
            logger.info(f"[{self.name}] 发现 {len(new_notices)} 条新通知")

        return new_notices
    
    def get_stats(self) -> Dict:
        """获取监测状态统计"""
        return {
            "name": self.name,
            "url": self.url,
            "seen_count": len(self.seen_items),
            "interval_minutes": self.interval_minutes
        }
