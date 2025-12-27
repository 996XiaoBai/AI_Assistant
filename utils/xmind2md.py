import sys
import os
from xmindparser import xmind_to_dict

# ================= 配置区域 =================
# 你可以在这里修改标题的深度
# 2 代表：Xmind的根节点(L1)和一级子节点(L2)是标题，从L3开始变成列表
# 3 代表：保留更多标题，从L4才开始变成列表
MAX_HEADER_LEVEL = 2


# ===========================================

def extract_notes(topic):
    """提取备注"""
    note = topic.get('note', '')
    if isinstance(note, dict):
        return note.get('plain', {}).get('content', '').strip()
    return str(note).strip()


def write_topic(topic, file_handle, level=1):
    """
    递归写入节点，根据层级动态计算缩进
    """
    title = topic.get('title', '未命名节点')
    note_content = extract_notes(topic)

    # --- 动态缩进核心逻辑 ---

    if level <= MAX_HEADER_LEVEL:
        # 如果当前层级还在“标题范围”内
        # level 1 -> ## (因为文件名占了#)
        # level 2 -> ###
        header_hashes = "#" * (level + 1)
        file_handle.write(f"{header_hashes} {title}\n\n")

    else:
        # 如果当前层级超过了标题范围，转为列表，并计算缩进
        # 计算公式：当前层级 - (最大标题层级 + 1)
        # 例子：若 Max=2，当前是 Level 3。 3 - 3 = 0 (无缩进列表)
        # 例子：若 Max=2，当前是 Level 4。 4 - 3 = 1 (1个缩进单位)
        indent_units = level - (MAX_HEADER_LEVEL + 1)
        indent = "  " * indent_units
        file_handle.write(f"{indent}- {title}\n")

    # --- 处理备注 ---
    if note_content:
        # 计算备注的缩进：如果是标题，不缩进；如果是列表，跟列表对齐
        if level <= MAX_HEADER_LEVEL:
            note_indent = ""
        else:
            indent_units = level - (MAX_HEADER_LEVEL + 1)
            note_indent = "  " * indent_units

        file_handle.write(f"{note_indent}> 📝 {note_content}\n\n")

    # --- 递归处理子节点 ---
    if 'topics' in topic:
        for sub_topic in topic['topics']:
            write_topic(sub_topic, file_handle, level + 1)


def convert_xmind_to_md(xmind_path, output_path=None):
    if not os.path.exists(xmind_path):
        print(f"错误: 找不到文件 {xmind_path}")
        return

    file_name_with_ext = os.path.basename(xmind_path)
    file_name_no_ext = os.path.splitext(file_name_with_ext)[0]

    if output_path is None:
        output_path = os.path.join(os.path.dirname(xmind_path), file_name_no_ext + ".md")

    try:
        data = xmind_to_dict(xmind_path)

        with open(output_path, 'w', encoding='utf-8') as f:
            # 写入文件名作为一级标题 #
            f.write(f"# {file_name_no_ext}\n\n")

            for sheet in data:
                root_topic = sheet.get('topic', {})
                write_topic(root_topic, f, level=1)

                if len(data) > 1:
                    f.write("\n---\n\n")

        print(f"✅ 转换成功！\n文件已保存: {output_path}")
        print(f"当前配置: 前 {MAX_HEADER_LEVEL} 层为标题，之后的层级自动保持缩进。")

    except Exception as e:
        print(f"❌ 错误: {str(e)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("请拖入 Xmind 文件。")
    else:
        convert_xmind_to_md(sys.argv[1])