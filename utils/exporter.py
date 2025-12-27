import os
import json
import logging
import pandas as pd

logger = logging.getLogger(__name__)


class DataExporter:
    """
    数据导出工具类
    负责将数据清洗并保存为 json, xlsx, csv, md 格式
    """

    @staticmethod
    def _clean_for_markdown(df):
        """
        🔥 [核心] Markdown 数据清洗函数
        1. 将字典/列表对象转为字符串，避免显示成代码
        2. 将换行符 \n 替换为 <br>，防止表格错位
        3. 转义管道符 |
        """
        df_md = df.copy()

        def clean_cell(cell):
            if cell is None:
                return ""

            # 处理多维表格的复杂字段 (列表或字典)
            if isinstance(cell, (list, dict)):
                try:
                    # 尝试提取 bitable 特有的 text 字段
                    if isinstance(cell, dict) and 'text' in cell:
                        cell = cell['text']
                    # 尝试提取 bitable 人员字段
                    elif isinstance(cell, list) and len(cell) > 0 and isinstance(cell[0], dict) and 'name' in cell[0]:
                        cell = ", ".join([item['name'] for item in cell])
                    else:
                        # 其他情况转 json 字符串
                        cell = json.dumps(cell, ensure_ascii=False)
                except:
                    cell = str(cell)

            # 强制转字符串
            cell_str = str(cell)

            # 🔥 关键：修复 Markdown 表格显示异常
            # 1. 换行符转 HTML
            cell_str = cell_str.replace("\n", "<br>").replace("\r", "")
            # 2. 管道符转义
            cell_str = cell_str.replace("|", "\|")

            return cell_str

        # 应用到整个 DataFrame
        return df_md.map(clean_cell)

    @classmethod
    def save(cls, data, output_dir, filename, fmt="json"):
        """统一保存入口"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        base_name = os.path.splitext(filename)[0]
        fmt = fmt.lower()

        # 兼容写法
        if fmt == "markdown": fmt = "md"
        if fmt == "excel": fmt = "xlsx"

        try:
            if fmt == "json":
                cls._save_json(data, output_dir, base_name)
            elif fmt == "xlsx":
                cls._save_excel(data, output_dir, base_name)
            elif fmt == "csv":
                cls._save_csv(data, output_dir, base_name)
            elif fmt == "md":
                # 👇 调用 Markdown 保存逻辑
                cls._save_markdown(data, output_dir, base_name)
            else:
                logger.error(f"❌ 不支持的格式: {fmt}")
        except Exception as e:
            logger.error(f"❌ 保存文件失败 [{filename}]: {e}")

    # ... (JSON, Excel, CSV 的保存方法省略，为了节省篇幅，逻辑同前) ...
    # 为了完整性，这里补全 Excel/JSON/CSV 代码：

    @staticmethod
    def _save_json(data, output_dir, base_name):
        path = os.path.join(output_dir, f"{base_name}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 JSON 已保存: {path}")

    @staticmethod
    def _save_excel(data, output_dir, base_name):
        path = os.path.join(output_dir, f"{base_name}.xlsx")
        with pd.ExcelWriter(path, engine='openpyxl') as writer:
            for sheet_name, content in data.items():
                if not content: continue
                safe_name = sheet_name.replace("/", "_")[:30]
                df = pd.DataFrame(content)
                header = isinstance(content[0], dict)
                df.to_excel(writer, sheet_name=safe_name, index=False, header=header)
        logger.info(f"📊 Excel 已保存: {path}")

    @staticmethod
    def _save_csv(data, output_dir, base_name):
        for sheet_name, content in data.items():
            if not content: continue
            safe_name = sheet_name.replace("/", "_").replace(" ", "_")
            path = os.path.join(output_dir, f"{base_name}_{safe_name}.csv")
            df = pd.DataFrame(content)
            header = isinstance(content[0], dict)
            df.to_csv(path, index=False, header=header, encoding='utf-8-sig')
            logger.info(f"📄 CSV 已保存: {path}")

    # 👇👇👇 这里是 Markdown 的保存逻辑 👇👇👇
    @classmethod
    def _save_markdown(cls, data, output_dir, base_name):
        path = os.path.join(output_dir, f"{base_name}.md")
        with open(path, "w", encoding="utf-8") as f:
            # 写入文档大标题
            f.write(f"# {base_name}\n\n")

            for sheet_name, content in data.items():
                if not content: continue

                # 写入子表标题
                f.write(f"## {sheet_name}\n\n")

                df = pd.DataFrame(content)

                # 🔥 调用上面的清洗函数
                df_clean = cls._clean_for_markdown(df)

                try:
                    # 生成 Markdown 表格
                    md_table = df_clean.to_markdown(index=False, tablefmt="github")
                    f.write(md_table)
                except ImportError:
                    logger.error("❌ 生成 Markdown 失败：请安装 tabulate 库 (pip install tabulate)")
                    return

                # 分割线
                f.write("\n\n---\n\n")

        logger.info(f"📝 Markdown 已保存: {path}")