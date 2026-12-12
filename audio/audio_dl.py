import argparse
import subprocess
import os
import sys

def main():
    # 1. 设置命令行参数解析
    parser = argparse.ArgumentParser(description="从 YouTube 下载音频并转换为高质量 m4a")
    parser.add_argument("url", help="YouTube 视频的 URL 链接")
    parser.add_argument("--keep", action="store_true", help="保留原始的 webm 文件（默认会删除）")
    args = parser.parse_args()

    url = args.url

    print(f"[*] 正在解析视频: {url}")

    # 2. 获取预期的文件名 (静默模式提取文件名)
    # 使用 bestaudio[ext=webm] 强制下载 webm 格式
    filename_cmd = [
        "yt-dlp", 
        "-f", "bestaudio[ext=webm]", 
        "--get-filename", 
        "-o", "%(title)s.%(ext)s", 
        url
    ]
    
    try:
        filename_result = subprocess.run(filename_cmd, capture_output=True, text=True, check=True)
        webm_file = filename_result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print("[-] 无法获取视频信息或不支持 webm 格式的音频。")
        sys.exit(1)

    if not webm_file:
        print("[-] 无法解析文件名。")
        sys.exit(1)

    print(f"[*] 目标下载文件: {webm_file}")

    # 3. 使用 yt-dlp 下载 webm
    print("[*] 开始下载...")
    download_cmd = [
        "yt-dlp",
        "-f", "bestaudio[ext=webm]",
        "-o", webm_file,
        url
    ]
    
    try:
        subprocess.run(download_cmd, check=True)
    except subprocess.CalledProcessError:
        print("[-] 下载失败。")
        sys.exit(1)

    # 4. 使用 ffmpeg 将 webm 转换为 高质量 m4a (AAC 编码, 320k 码率)
    base_name, _ = os.path.splitext(webm_file)
    m4a_file = f"{base_name}.m4a"
    
    print(f"[*] 正在转换为高质量 m4a: {m4a_file}")
    
    # ffmpeg 参数解析:
    # -y: 覆盖同名文件
    # -i: 输入文件
    # -vn: 丢弃视频流（纯音频）
    # -c:a aac: 使用 AAC 编码器 (m4a 的标准编码)
    # -b:a 320k: 设置音频码率为 320kbps（高质量）
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-i", webm_file,
        "-vn",
        "-c:a", "aac",
        "-b:a", "320k",
        m4a_file
    ]

    try:
        # 将 ffmpeg 的输出重定向到 DEVNULL 以保持终端整洁，如果需要查看进度可移除 stdout 和 stderr 参数
        subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print("[+] 转换成功！")
    except subprocess.CalledProcessError:
        print("[-] 转换失败，请检查是否已正确安装 ffmpeg。")
        sys.exit(1)

    # 5. 清理原始文件
    if not args.keep:
        try:
            os.remove(webm_file)
            print(f"[*] 已清理原始文件: {webm_file}")
        except OSError:
            print(f"[-] 无法删除原始文件: {webm_file}")

    print(f"[+] 全部完成！最终文件: {m4a_file}")

if __name__ == "__main__":
    main()
