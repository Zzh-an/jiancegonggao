"""
企业微信推送模块
支持 Webhook 机器人推送消息
"""

import requests
import json
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WeChatNotifier:
    """企业微信消息推送"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
        self.headers = {
            "Content-Type": "application/json; charset=utf-8"
        }
    
    def send_text(self, content: str) -> bool:
        """发送文本消息"""
        payload = {
            "msgtype": "text",
            "text": {
                "content": content
            }
        }
        return self._send(payload)
    
    def send_markdown(self, content: str) -> bool:
        """发送 Markdown 消息"""
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "content": content
            }
        }
        return self._send(payload)
    
    def send_notice_alert(self, monitor_name: str, notices: List[Dict]) -> bool:
        """
        发送通知公告推送
        
        Args:
            monitor_name: 监测任务名称
            notices: 新通知列表
        """
        if not notices:
            return True
        
        # 构建消息
        lines = [f"📢 **{monitor_name}** 有新通知", ""]
        
        for i, notice in enumerate(notices[:10], 1):  # 最多显示10条
            title = notice.get("title", "无标题")
            url = notice.get("url", "#")
            time_str = notice.get("time", notice.get("timestamp", ""))

            # 使用 Markdown 超链接格式 [标题](URL)
            lines.append(f"{i}. [{title}]({url})")
            if time_str:
                lines.append(f"   🕐 {time_str}")
            lines.append("")
        
        if len(notices) > 10:
            lines.append(f"... 还有 {len(notices) - 10} 条新通知")
        
        content = "\n".join(lines)
        
        logger.info(f"[{monitor_name}] 发送 {len(notices)} 条通知到企业微信")
        return self.send_markdown(content)
    
    def _send(self, payload: Dict) -> bool:
        """发送请求到企业微信"""
        try:
            response = requests.post(
                self.webhook_url,
                headers=self.headers,
                data=json.dumps(payload).encode("utf-8"),
                timeout=10
            )
            result = response.json()
            
            if result.get("errcode") == 0:
                logger.info("企业微信推送成功")
                return True
            else:
                logger.error(f"企业微信推送失败: {result}")
                return False
        except Exception as e:
            logger.error(f"发送企业微信消息异常: {e}")
            return False
