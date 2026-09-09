"""
主程序 - 通知公告监测调度器
适配 GitHub Actions 单次运行模式
"""

import yaml
import logging
import os
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv

from monitor import NoticeMonitor
from notifier import WeChatNotifier

# 加载环境变量
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    """主入口 - 单次运行模式（适合 GitHub Actions）"""
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "monitors.yaml")
    
    # 加载配置
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    monitor_configs = config.get("monitors", [])
    
    # 初始化推送器
    webhook_url = os.getenv("WECHAT_WEBHOOK")
    if not webhook_url:
        logger.warning("未设置 WECHAT_WEBHOOK，将使用测试模式")
        notifier = None
    else:
        notifier = WeChatNotifier(webhook_url)
    
    logger.info("=" * 50)
    logger.info("通知公告监测服务启动")
    logger.info(f"监测站点数: {len(monitor_configs)}")
    logger.info(f"推送方式: {'企业微信' if notifier else '测试模式（未配置 Webhook）'}")
    logger.info("=" * 50)
    
    # 检查每个监测任务
    for cfg in monitor_configs:
        monitor = NoticeMonitor(cfg)
        logger.info(f"正在检查: {monitor.name}")
        
        try:
            new_notices = monitor.check_new_notices()
            
            if new_notices and notifier:
                notifier.send_notice_alert(monitor.name, new_notices)
            elif new_notices:
                logger.info(f"[{monitor.name}] 发现 {len(new_notices)} 条新通知（无 Webhook，跳过推送）")
            
            stats = monitor.get_stats()
            logger.info(f"监测结果: {stats}")
            
        except Exception as e:
            logger.error(f"检查 {cfg.get('name')} 时出错: {e}")
    
    logger.info("监测完成，程序退出。")


if __name__ == "__main__":
    main()
