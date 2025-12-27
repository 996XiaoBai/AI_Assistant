import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

APP_ID = os.getenv("FEISHU_APP_ID")
APP_SECRET = os.getenv("FEISHU_APP_SECRET")
BASE_TOKEN = os.getenv("FEISHU_BASE_TOKEN")

if not all([APP_ID, APP_SECRET, BASE_TOKEN]):
    raise ValueError("❌ 配置文件 .env 缺失必要信息，请检查！")