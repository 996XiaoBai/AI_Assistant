import requests
import logging
import time
from typing import Optional, Dict, Any

# 设置日志
logger = logging.getLogger(__name__)


class FeishuOpenAPI:
    """飞书开放平台底层客户端：负责鉴权、发请求、处理重试"""

    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.token = None
        self._expire_time = 0

    def _get_token(self):
        """获取 Token，带缓存机制"""
        # 如果 Token 还在有效期内，直接返回
        if self.token and time.time() < self._expire_time:
            return self.token

        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        resp = requests.post(url, json={"app_id": self.app_id, "app_secret": self.app_secret})
        data = resp.json()

        if data.get("code") == 0:
            self.token = data.get("tenant_access_token")
            # 提前 600 秒过期，留出缓冲时间
            self._expire_time = time.time() + data.get("expire", 7200) - 600
            logger.info("✅ 刷新 Access Token 成功")
            return self.token
        else:
            logger.error(f"❌ 获取 Token 失败: {data}")
            raise Exception("Auth Failed")

    def request(self, method: str, endpoint: str, params: dict = None, json_data: dict = None) -> Dict:
        """
        统一请求入口：自动加 Token，自动处理非 200 错误，可添加重试逻辑
        """
        url = f"https://open.feishu.cn/open-apis{endpoint}"

        # 简单的重试逻辑 (生产环境建议用 tenacity 库)
        for attempt in range(3):
            try:
                token = self._get_token()
                headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

                response = requests.request(method, url, headers=headers, params=params, json=json_data)
                response.raise_for_status()  # HTTP 报错直接抛异常

                res_json = response.json()
                if res_json.get("code") == 0:
                    return res_json
                else:
                    logger.warning(f"⚠️ API 业务错误: {res_json.get('msg')} (Attempt {attempt + 1})")

            except Exception as e:
                logger.error(f"❌ 请求异常: {e} (Attempt {attempt + 1})")
                time.sleep(1)  # 失败等待1秒

        raise Exception(f"请求失败: {endpoint}")