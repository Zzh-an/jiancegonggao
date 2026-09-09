"""
主程序 - 通知公告监测调度器
"""

import yaml
import logging
import os
from datetime import datetime
from typing import List, Dict
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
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


class NoticeScheduler:
    """通知公告监测调度器"""
    
    def __init__(self, config_path: str = "monitors.yaml", env_path: str = ".env"):
        self.monitors: List[NoticeMonitor] = []
        self.notifier = None
        self.scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
        
        # 加载配置
        self.config = self._load_config(config_path)
        
        # 初始化推送器
        self._init_notifier()
        
        # 添加监测任务
        self._add_monitors()
    
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    
    def _init_notifier(self):
        """初始化推送器"""
        webhook_url = os.getenv("WECHAT_WEBHOOK")
        if not webhook_url:
            logger.warning("未设置 WECHAT_WEBHOOK，将使用测试模式")
            self.notifier = None
            return
        
        self.notifier = WeChatNotifier(webhook_url)
    
    def _add_monitors(self):
        """添加所有监测任务"""
        monitor_configs = self.config.get("monitors", [])
        
        for cfg in monitor_configs:
            monitor = NoticeMonitor(cfg)
            self.monitors.append(monitor)
            
            # 添加定时任务
            interval_minutes = cfg.get("interval_minutes", 60)
            self.scheduler.add_job(
                self._check_monitor,
                IntervalTrigger(minutes=interval_minutes),
                args=[monitor],
                id=f"monitor_{cfg.get('name', '')}",
                name=cfg.get("name", "未命名")
            )
            
            logger.info(f"已添加监测任务: {cfg.get('name')} (间隔: {interval_minutes}分钟)")
    
    def _check_monitor(self, monitor: NoticeMonitor):
        """检查单个监测任务"""
        logger.info(f"正在检查: {monitor.name}")
        
        try:
            new_notices = monitor.check_new_notices()
            
            if new_notices and self.notifier:
                self.notifier.send_notice_alert(monitor.name, new_notices)
            
            stats = monitor.get_stats()
            logger.info(f"监测结果: {stats}")
            
        except Exception as e:
            logger.error(f"检查 {monitor.name} 时出错: {e}")
    
    def start(self):
        """启动调度器"""
        logger.info("=" * 50)
        logger.info("通知公告监测服务启动")
        logger.info(f"监测站点数: {len(self.monitors)}")
        logger.info(f"推送方式: {'企业微信' if self.notifier else '测试模式（未配置 Webhook）'}")
        logger.info("=" * 50)
        
        # 立即执行一次检查
        for monitor in self.monitors:
            self._check_monitor(monitor)
        
        # 启动调度器
        self.scheduler.start()
        logger.info("调度器已启动，等待下一次检查...")
        
        # 保持运行
        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("收到中断信号，停止服务...")
            self.shutdown()
    
    def shutdown(self):
        """关闭服务"""
        self.scheduler.shutdown()
        logger.info("服务已关闭")


def main():
    """主入口"""
    scheduler = NoticeScheduler()
    scheduler.start()


if __name__ == "__main__":
    main()
