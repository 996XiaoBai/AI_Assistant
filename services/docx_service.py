# services/docx_service.py
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class DocxService:
    def __init__(self, client):
        self.client = client

    def get_document_blocks(self, document_id: str) -> List[Dict]:
        """
        获取文档的所有块信息 (Blocks)
        Docx API: /docx/v1/documents/{document_id}/blocks
        """
        endpoint = f"/docx/v1/documents/{document_id}/blocks"

        all_blocks = []
        page_token = None
        has_more = True

        logger.info(f"📄 开始读取文档: {document_id}")

        while has_more:
            params = {"page_size": 500}  # 文档块比较小，可以一次拉多点
            if page_token:
                params["page_token"] = page_token

            res = self.client.request("GET", endpoint, params=params)
            data = res.get("data", {})

            items = data.get("items", [])
            all_blocks.extend(items)

            has_more = data.get("has_more", False)
            page_token = data.get("page_token")

        logger.info(f"   共获取 {len(all_blocks)} 个文档块 (Blocks)")

        # 这里返回的是原始的 Block 列表 (JSON结构)
        # 如果需要转成 Markdown 或纯文本，需要额外写解析函数处理 all_blocks
        return all_blocks
    