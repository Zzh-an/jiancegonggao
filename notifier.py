"""
企业微信推送模块
"""

import requests
import json
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class WeChatNotifier:
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
        self.headers = {"Content-Type": "application/json; charset=utf-8"}

    def send_notice_alert(self, monitor_name: str, notices: List[Dict]) -> bool:
        if not notices:
            return True

        lines = [f"📢 **{monitor_name}** 有新通知", ""]
        for i, notice in enumerate(notices[:10], 1):
            title = notice.get("title", "无标题")
            url = notice.get("url", "#")
            time_str = notice.get("time", "")
            # 企业微信 Markdown 用 <a> 标签实现超链接
            lines.append(f'{i}. <a href="{url}">{title}</a>')
            if time_str:
                lines.append(f"   🕐 {time_str}")
            lines.append("")

        if len(notices) > 10:
            lines.append(f"... 还有 {len(notices) - 10} 条新通知")

        content = "\n".join(lines)
        logger.info(f"[{monitor_name}] 推送 {len(notices)} 条通知到企业微信")
        return self._send({"msgtype": "markdown", "markdown": {"content": content}})

    def _send(self, payload: Dict) -> bool:
        try:
            resp = requests.post(
                self.webhook_url,
                headers=self.headers,
                data=json.dumps(payload).encode("utf-8"),
                timeout=10
            )
            result = resp.json()
            if result.get("errcode") == 0:
                logger.info("推送成功")
                return True
            else:
                logger.error(f"推送失败: {result}")
                return False
        except Exception as e:
            logger.error(f"推送异常: {e}")
            return False
