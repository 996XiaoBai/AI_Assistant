from typing import List, Dict
from client import FeishuOpenAPI
import logging

logger = logging.getLogger(__name__)


class BitableService:
    def __init__(self, client: FeishuOpenAPI):
        self.client = client

    def get_all_tables(self, app_token: str) -> List[Dict]:
        """获取所有数据表信息"""
        endpoint = f"/bitable/v1/apps/{app_token}/tables"
        res = self.client.request("GET", endpoint, params={"page_size": 100})
        return res.get("data", {}).get("items", [])

    def fetch_all_records(self, app_token: str, table_id: str) -> List[Dict]:
        """获取单个表的全量数据（自动处理分页）"""
        endpoint = f"/bitable/v1/apps/{app_token}/tables/{table_id}/records"

        all_records = []
        page_token = None
        has_more = True

        while has_more:
            params = {"page_size": 100}
            if page_token:
                params["page_token"] = page_token

            res = self.client.request("GET", endpoint, params=params)
            data = res.get("data", {})

            items = data.get("items", [])
            all_records.extend(items)

            has_more = data.get("has_more", False)
            page_token = data.get("page_token")

            logger.debug(f"   已加载 {len(all_records)} 条...")

        return all_records