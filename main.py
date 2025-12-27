import logging
import yaml
import os
import argparse
import config
from client import FeishuOpenAPI

# 引入服务
from services.bitable_service import BitableService
from services.docx_service import DocxService
from services.sheet_service import SheetService

# 引入刚刚写的导出器
from utils.exporter import DataExporter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def load_config(file_path="tasks.yaml"):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"❌ 配置文件 {file_path} 不存在！")
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    # 1. 解析命令行
    parser = argparse.ArgumentParser(description="飞书数据同步工具")
    parser.add_argument("-f", "--format", help="强制指定格式 (json/xlsx/csv/md)")
    parser.add_argument("-t", "--task", help="仅运行指定任务")
    parser.add_argument("-o", "--out", help="自定义输出目录")
    args = parser.parse_args()

    # 2. 初始化
    client = FeishuOpenAPI(config.APP_ID, config.APP_SECRET)
    services = {
        "bitable": BitableService(client),
        "docx": DocxService(client),
        "sheet": SheetService(client)
    }

    # 3. 读配置
    try:
        yaml_config = load_config("tasks.yaml")
        tasks = yaml_config.get("tasks", [])
        default_dir = yaml_config.get("settings", {}).get("output_dir", "./output")
        output_dir = args.out if args.out else default_dir
    except Exception as e:
        logger.error(f"❌ 初始化失败: {e}")
        return

    logger.info(f"🚀 开始执行任务...")

    # 4. 循环任务
    for task in tasks:
        if args.task and args.task not in task.get("name"): continue

        # 确定最终格式 (命令行 > yaml配置)
        final_format = args.format if args.format else task.get("format", "json")

        task_type = task.get("type")
        token = task.get("token")

        logger.info(f"\n🔹 执行任务: [{task.get('name')}] -> {final_format}")

        try:
            service = services.get(task_type)
            if not service: continue

            result_data = {}

            # --- API 数据抓取逻辑 ---
            if task_type == "bitable":
                tables = service.get_all_tables(token)
                target = task.get("target_tables")
                for t in tables:
                    if target and t['name'] not in target: continue
                    logger.info(f"   📥 同步子表: {t['name']}")
                    recs = service.fetch_all_records(token, t['table_id'])
                    result_data[t['name']] = [r['fields'] for r in recs]

            elif task_type == "docx":
                result_data = {"文档内容": service.get_document_blocks(token)}

            elif task_type == "sheet":
                sheets = service.get_sheets_meta(token)
                target = task.get("target_sheets")
                for s in sheets:
                    if target and s['title'] not in target: continue
                    logger.info(f"   📥 同步 Sheet: {s['title']}")
                    result_data[s['title']] = service.get_sheet_values(token, s['sheet_id'])

            # --- 保存数据 (调用 Exporter) ---
            if result_data:
                # 这里会自动调用 Exporter 里的 save 方法
                # 如果 final_format 是 "md"，它就会走 _save_markdown 逻辑
                DataExporter.save(result_data, output_dir, task.get("output_file"), fmt=final_format)
            else:
                logger.warning("⚠️ 无数据")

        except Exception as e:
            logger.error(f"❌ 任务失败: {e}")

    logger.info("\n✅ 全部完成。")


if __name__ == "__main__":
    main()