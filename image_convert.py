import argparse
import glob
import os
import subprocess
import sys


def convert_file(file_path, target_format):
    """将单个图片文件转换为目标格式，保存在输入文件所在文件夹。"""
    base_name = os.path.splitext(file_path)[0]
    output_path = f"{base_name}.{target_format}"
    # 构建 ffmpeg 命令 (-y 参数表示覆盖已存在同名输出文件)
    cmd = ["ffmpeg", "-i", file_path, "-y", output_path]

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"转换成功: {output_path}")
        return True
    except subprocess.CalledProcessError:
        print(f"错误: FFmpeg 转换失败: {file_path}")
        return False
    except FileNotFoundError:
        print("错误: 未找到 ffmpeg 命令，请确保已通过 `brew install ffmpeg` 安装。")
        sys.exit(1)


def _is_target_format(arg):
    """判断最后一个位置参数是否为目标格式（而非文件、文件夹或通配符路径）。"""
    if os.path.exists(arg) or glob.has_magic(arg):
        return False
    if os.sep in arg or (os.altsep and os.altsep in arg):
        return False
    # 类似 foo.heic 的文件名视为路径；jpg 或 .jpg 视为格式名
    if not arg.startswith(".") and "." in arg:
        return False
    return True


def _expand_inputs(input_paths):
    """展开路径中的通配符，返回待处理的路径列表。"""
    resolved = []
    for item in input_paths:
        if glob.has_magic(item):
            matches = sorted(glob.glob(item))
            if not matches:
                print(f"提示: 未找到匹配 '{item}' 的文件。")
            else:
                resolved.extend(matches)
        else:
            resolved.append(item)
    return resolved


def convert_heic(input_paths, target_format="jpg"):
    if isinstance(input_paths, str):
        input_paths = [input_paths]

    # 清理并统一格式后缀名（如 .jpeg -> .jpg）
    target_format = target_format.lstrip(".").lower()

    expanded_paths = _expand_inputs(input_paths)
    if not expanded_paths:
        sys.exit(1)

    has_error = False
    for input_path in expanded_paths:
        if not os.path.exists(input_path):
            print(f"错误: 找不到文件或文件夹 {input_path}")
            has_error = True
            continue

        if os.path.isdir(input_path):
            # 支持传入文件夹，批量转换该文件夹下的 HEIC 文件，并保存在该文件夹内
            heic_files = [
                f for f in os.listdir(input_path)
                if f.lower().endswith((".heic", ".heif"))
            ]
            if not heic_files:
                print(f"提示: 文件夹 '{input_path}' 内未找到 HEIC/HEIF 图片文件。")
                continue
            for file in sorted(heic_files):
                file_path = os.path.join(input_path, file)
                if not convert_file(file_path, target_format):
                    has_error = True
        else:
            if not convert_file(input_path, target_format):
                has_error = True

    if has_error:
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HEIC 图片格式转换工具")
    parser.add_argument(
        "inputs",
        nargs="+",
        help="要转换的图片路径（支持通配符/多个文件）或文件夹路径，可在末尾指定目标格式（默认: jpg）",
    )

    args = parser.parse_args()
    if len(args.inputs) >= 2 and _is_target_format(args.inputs[-1]):
        input_list = args.inputs[:-1]
        fmt = args.inputs[-1]
    else:
        input_list = args.inputs
        fmt = "jpg"

    convert_heic(input_list, fmt)
