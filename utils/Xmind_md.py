import zipfile
import json
import os
import sys


def extract_xmind_data(xmind_path):
    """ 解压并读取数据 (保持不变) """
    if not os.path.exists(xmind_path):
        print(f"错误：找不到文件 {xmind_path}")
        return None
    try:
        with zipfile.ZipFile(xmind_path, 'r') as zf:
            if 'content.json' not in zf.namelist():
                return None
            content = zf.read('content.json')
            data = json.loads(content)
            # 兼容不同版本的 Xmind 结构
            if isinstance(data, list):
                return data[0]['rootTopic']
            elif isinstance(data, dict):
                return data.get('rootTopic')
            return None
    except Exception as e:
        print(f"读取出错: {e}")
        return None


def process_node(node, level=1):
    md_content = ""

    # 获取标题，如果为空则跳过
    title = node.get('title', '').strip()

    # --- 核心修复：处理多行文本的缩进 ---

    # 如果是标题层级 (1-3级)，我们通常不希望标题里有换行，
    # 否则 Markdown 解析器会把标题打断。这里把换行符变成空格。
    if level < 4:
        if title:
            clean_title = title.replace('\n', ' ')
            md_content += f"{'#' * level} {clean_title}\n\n"

    # 如果是列表层级 (4级及以上)
    else:
        if title:
            # 1. 计算当前层级的缩进 (使用4个空格)
            base_indent = "    " * (level - 4)

            # 2. 将节点内容按换行符切割成多行
            lines = title.split('\n')

            for i, line in enumerate(lines):
                line = line.strip()
                if not line: continue  # 跳过空行

                if i == 0:
                    # 第一行：加上列表符号 "- "
                    md_content += f"{base_indent}- {line}\n"
                else:
                    # 后续行：核心修复点！
                    # 必须在缩进的基础上，再加2个空格，以对齐上面的文字开头
                    # 这样 Markdown 才会认为这行文字是属于上面那个列表项的
                    md_content += f"{base_indent}  {line}\n"

    # 处理备注 (Notes)
    notes = node.get('notes', {}).get('plain', {}).get('content', '')
    if notes:
        # 清洗备注中的换行，防止打断引用块
        clean_notes = notes.replace('\n', ' ')
        if level < 4:
            md_content += f"> 📝 {clean_notes}\n\n"
        else:
            # 列表下的备注，同样需要严格对齐缩进
            indent = "    " * (level - 4 + 1)
            md_content += f"{indent}> 📝 {clean_notes}\n"

    # 处理子节点
    children = node.get('children', {}).get('attached', [])
    for child in children:
        md_content += process_node(child, level + 1)

    return md_content


def main():
    if len(sys.argv) < 2:
        print("使用方法: python xmind2md.py <您的文件.xmind>")
        return

    xmind_file = sys.argv[1]
    output_file = xmind_file.rsplit('.', 1)[0] + ".md"

    print(f"正在转换 (已启用多行缩进修复): {xmind_file} ...")

    root_topic = extract_xmind_data(xmind_file)
    if root_topic:
        full_markdown = process_node(root_topic)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(full_markdown)
        print(f"✅ 转换成功！修复后的文件已保存: {output_file}")


if __name__ == "__main__":
    main()