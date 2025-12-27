# services/sheet_service.py
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class SheetService:
    def __init__(self, client):
        self.client = client

    def get_sheets_meta(self, spreadsheet_token: str) -> List[Dict]:
        """第一步：获取电子表格中有哪些 Sheet 页"""
        # API: 获取电子表格信息
        endpoint = f"/sheets/v3/spreadsheets/{spreadsheet_token}/sheets/query"
        res = self.client.request("GET", endpoint)
        return res.get("data", {}).get("sheets", [])

    def get_sheet_values(self, spreadsheet_token: str, sheet_id: str) -> List[List]:
        """
        第二步：获取某个 Sheet 页的所有数据
        注意：飞书普通表格读取通常需要指定范围，这里演示读取整表
        """
        # 这里的 range 格式为 "sheetId!A1:Z" 可以读取该范围
        # 也可以只传 sheet_id，API 会尝试读取有效范围
        read_range = f"{sheet_id}"
        endpoint = f"/sheets/v2/spreadsheets/{spreadsheet_token}/values/{read_range}"

        res = self.client.request("GET", endpoint)

        # 返回的是二维数组 [[col1, col2], [col1, col2]]
        values = res.get("data", {}).get("valueRange", {}).get("values", [])
        logger.info(f"   Sheet [{sheet_id}] 读取到 {len(values)} 行数据")
        return values