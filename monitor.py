"""
通知公告监测核心模块
"""

import requests
import re
import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Optional
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NoticeMonitor:
    """通知公告监测器"""

    def __init__(self, config: Dict):
        self.name = config.get("name", "未命名监测")
        self.url = config.get("url", "")

        # 用 URL 的 hash 生成状态文件路径（与程序运行位置无关）
        url_hash = hashlib.md5(self.url.encode()).hexdigest()[:8]
        self.state_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), f".state_{url_hash}.json")

        self.seen_items = self._load_state()

        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }

    def fetch_page(self) -> Optional[str]:
        try:
            resp = requests.get(self.url, headers=self.headers, timeout=30)
            resp.encoding = resp.apparent_encoding
            return resp.text
        except Exception as e:
            logger.error(f"[{self.name}] 获取页面失败: {e}")
            return None

    def parse_js_data(self, html: str) -> List[Dict]:
        notices = []
        match = re.search(r'var\s+dataList\s*=\s*(\[.*?\]);', html, re.DOTALL)
        if not match:
            match = re.search(r'dataList\s*=\s*(\[.*?\]);', html, re.DOTALL)

        if match:
            try:
                data = json.loads(match.group(1))
                if isinstance(data, list) and len(data) > 0:
                    for item in data[0].get("infolist", []):
                        url = item.get("url", "")
                        notices.append({
                            "id": url,
                            "title": item.get("title", ""),
                            "url": url,
                            "time": item.get("daytime", ""),
                        })
            except json.JSONDecodeError as e:
                logger.error(f"[{self.name}] JSON 解析失败: {e}")
        return notices

    def check_new_notices(self) -> List[Dict]:
        html = self.fetch_page()
        if not html:
            return []

        notices = self.parse_js_data(html)
        new_notices = [n for n in notices if n["id"] not in self.seen_items]

        for n in new_notices:
            self.seen_items.add(n["id"])
        self._save_state()

        if new_notices:
            logger.info(f"[{self.name}] 发现 {len(new_notices)} 条新通知")
        else:
            logger.info(f"[{self.name}] 无新通知（已监测 {len(self.seen_items)} 条）")

        return new_notices

    def _load_state(self) -> set:
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return set(json.load(f).get('seen_urls', []))
        except Exception as e:
            logger.warning(f"[{self.name}] 加载状态失败: {e}")
        return set()

    def _save_state(self):
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump({'seen_urls': list(self.seen_items)}, f, ensure_ascii=False)
        except Exception as e:
            logger.warning(f"[{self.name}] 保存状态失败: {e}")
