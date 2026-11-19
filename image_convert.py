import argparse
import subprocess
import os
import sys

def convert_heic(input_path, target_format="jpg"):
    # 检查输入文件或文件夹是否存在
    if not os.path.exists(input_path):
        print(f"错误: 找不到文件或文件夹 {input_path}")
        sys.exit(1)
        
    # 清理并统一格式后缀名（如 .jpeg -> .jpg）
    target_format = target_format.lstrip(".").lower()
    
    if os.path.isdir(input_path):
        # 支持传入文件夹，批量转换该文件夹下的 HEIC 文件，并保存在该文件夹内
        heic_files = [
            f for f in os.listdir(input_path)
            if f.lower().endswith((".heic", ".heif"))
        ]
        if not heic_files:
            print(f"提示: 文件夹 '{input_path}' 内未找到 HEIC/HEIF 图片文件。")
            return
        for file in sorted(heic_files):
            file_path = os.path.join(input_path, file)
            base_name = os.path.splitext(file_path)[0]
            output_path = f"{base_name}.{target_format}"
            cmd = ["ffmpeg", "-i", file_path, "-y", output_path]
            try:
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"转换成功: {output_path}")
            except subprocess.CalledProcessError:
                print(f"错误: FFmpeg 转换失败: {file_path}")
            except FileNotFoundError:
                print("错误: 未找到 ffmpeg 命令，请确保已通过 `brew install ffmpeg` 安装。")
                return
        return

    # 拼接输出文件路径（保存在输入文件所在文件夹）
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
    parser.add_argument("input_path", help="要转换的 HEIC 图片路径或包含 HEIC 图片的文件夹路径")
    parser.add_argument("target_format", nargs="?", default="jpg", help="目标图片格式（默认: jpg）")

    args = parser.parse_args()
    convert_heic(args.input_path, args.target_format)
