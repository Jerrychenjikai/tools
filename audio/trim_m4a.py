import argparse
import subprocess
import sys
import os

def get_duration(file_path):
    """使用 ffprobe 获取音频总时长（秒）"""
    cmd = [
        'ffprobe', 
        '-v', 'error', 
        '-show_entries', 'format=duration', 
        '-of', 'default=noprint_wrappers=1:nokey=1', 
        file_path
    ]
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(result.stdout.strip())
    except subprocess.CalledProcessError:
        print("错误：无法读取文件信息，请确保文件存在且已安装 ffprobe。")
        sys.exit(1)
    except ValueError:
        print("错误：无法解析时长。")
        sys.exit(1)

def trim_audio(input_file, trim_seconds=12, from_start=False):
    if not os.path.isfile(input_file):
        print(f"错误：找不到文件 '{input_file}'")
        sys.exit(1)

    if trim_seconds < 0:
        print(f"错误：裁剪时长（{trim_seconds}秒）不能为负数。")
        sys.exit(1)

    # 1. 获取总时长
    duration = get_duration(input_file)
    print(f"原音频时长: {duration:.2f} 秒")

    # 2. 计算需要保留的时长
    new_duration = duration - trim_seconds
    if new_duration <= 0:
        print(f"错误：音频总时长（{duration:.2f}秒）小于或等于要裁剪的时长（{trim_seconds}秒）。")
        sys.exit(1)

    # 3. 构造输出文件名 (例如: audio.m4a -> audio_trimmed.m4a)
    base_name, ext = os.path.splitext(input_file)
    output_file = f"{base_name}_trimmed{ext}"

    # 如果输出文件已存在，先删除以防 ffmpeg 阻塞询问
    if os.path.exists(output_file):
        os.remove(output_file)

    # 4. 调用 ffmpeg 进行流复制截取 (不重新编码，音质100%保留)
    if from_start:
        cmd = [
            'ffmpeg',
            '-ss', str(trim_seconds),
            '-i', input_file,
            '-c', 'copy',  # 关键参数：直接复制音频流，不损失画质/音质
            output_file
        ]
        print(f"正在裁剪开头 {trim_seconds:.2f} 秒，保留剩余约 {new_duration:.2f} 秒...")
    else:
        cmd = [
            'ffmpeg',
            '-i', input_file,
            '-t', str(new_duration),
            '-c', 'copy',  # 关键参数：直接复制音频流，不损失画质/音质
            output_file
        ]
        print(f"正在裁剪，保留前 {new_duration:.2f} 秒...")

    try:
        # stderr=subprocess.DEVNULL 可以隐藏 ffmpeg 冗长的输出。如果遇到bug，可以把它去掉查看报错。
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(f"✅ 裁剪成功！已保存为: {output_file}")
    except subprocess.CalledProcessError:
        print("错误：ffmpeg 裁剪失败。")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="裁剪 m4a 文件开头或末尾的指定秒数，且不损失音质。")
    parser.add_argument("input_file", help="要处理的 m4a 音频文件路径")
    parser.add_argument("-s", "--seconds", type=float, default=12.0, help="要裁掉的秒数 (默认: 12)")
    parser.add_argument("--from-start", action="store_true", help="从开头裁剪指定秒数（默认从末尾裁剪）")
    
    args = parser.parse_args()
    
    trim_audio(args.input_file, args.seconds, from_start=args.from_start)
