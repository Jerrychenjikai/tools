import argparse
import subprocess
import os
import sys

def convert_heic(input_path, target_format="jpg"):
    # 检查输入文件是否存在
    if not os.path.exists(input_path):
        print(f"错误: 找不到文件 {input_path}")
        sys.exit(1)
        
    # 清理并统一格式后缀名（如 .jpeg -> .jpg）
    target_format = target_format.lstrip(".").lower()
    
    # 拼接输出文件路径
    base_name = os.path.splitext(input_path)[0]
    output_path = f"{base_name}.{target_format}"
    
    # 构建 ffmpeg 命令 (-y 参数表示覆盖已存在同名输出文件)
    cmd = ["ffmpeg", "-i", input_path, "-y", output_path]
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"转换成功: {output_path}")
    except subprocess.CalledProcessError:
        print("错误: FFmpeg 转换失败，请确认输入图片格式是否正确。")
    except FileNotFoundError:
        print("错误: 未找到 ffmpeg 命令，请确保已通过 `brew install ffmpeg` 安装。")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HEIC 图片格式转换工具")
    parser.add_argument("input_path", help="要转换的 HEIC 图片路径")
    parser.add_argument("target_format", nargs="?", default="jpg", help="目标图片格式（默认: jpg）")

    args = parser.parse_args()
    convert_heic(args.input_path, args.target_format)
