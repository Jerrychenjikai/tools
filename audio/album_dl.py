# -*- coding: utf-8 -*-
import sys
import subprocess
import re
import os
import glob

# ====================== 修复 Windows 编码问题 ======================
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
# ===================================================================

def time_to_seconds(t: str) -> float:
    """支持 0:00、1:23、01:02:30、1:23.45 等格式"""
    t = t.strip()
    if not t:
        return 0.0
    if ':' not in t:
        return float(t)
    parts = t.split(':')
    seconds = 0.0
    multiplier = 1
    for p in reversed(parts):
        seconds += float(p) * multiplier
        multiplier *= 60
    return seconds

def download_youtube_audio(url: str) -> str:
    """使用 yt-dlp 下载 YouTube 最高音质音频"""
    print(f"⬇️ 正在使用 yt-dlp 下载最高品质音频...")
    
    # 清理当前目录下可能残留的旧 temp_dl 文件
    for f in glob.glob("temp_dl.*"):
        os.remove(f)
        
    cmd = [
        'yt-dlp',
        '-f', 'bestaudio',          # 只下载最佳音频
        '-o', 'temp_dl.%(ext)s',    # 统一命名临时文件
        url
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        
        # 寻找刚才下载的文件（因为后缀可能是 webm 或 m4a）
        downloaded_files = glob.glob("temp_dl.*")
        if not downloaded_files:
            raise FileNotFoundError("未找到下载的音频文件。")
            
        print(f"✅ 下载完成: {downloaded_files[0]}")
        return downloaded_files[0]
    except Exception as e:
        print(f"❌ 下载失败，请检查网络或链接是否正确。错误信息: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # 更新命令行参数逻辑
    if len(sys.argv) < 3:
        print("用法:")
        print("  python split_album.py <YouTube链接> <tracks.txt>")
        print("示例:")
        print('  python split_album.py "https://www.youtube.com/watch?v=xxx" tracks.txt')
        sys.exit(1)

    youtube_url = sys.argv[1]
    tracks_file = sys.argv[2]

    # ====================== 1. 读取 tracks ======================
    if os.path.isfile(tracks_file):
        with open(tracks_file, 'r', encoding='utf-8') as f:
            tracks_str = f.read()
        print(f"✅ 已从文件读取 tracks: {tracks_file}")
    else:
        print(f"❌ 找不到时间戳文件: {tracks_file}")
        sys.exit(1)

    # ====================== 2. 解析 tracks ======================
    tracks = []
    for line in tracks_str.splitlines():
        line = line.strip()
        if not line or not line.startswith('#'):
            continue
            
        match = re.match(r'^#(\d+)\s+(.+)$', line)
        if match:
            num = int(match.group(1))
            rest = match.group(2)
            
            if ' - ' in rest:
                song, start = rest.rsplit(' - ', 1)
                tracks.append({"num": num, "song": song.strip(), "start": start.strip()})

    if not tracks:
        print("❌ 未检测到任何合法格式的轨道信息")
        sys.exit(1)

    tracks.sort(key=lambda x: x["num"])
    print(f"✅ 解析到 {len(tracks)} 首歌")
    print(tracks)

    # ====================== 3. 下载 YouTube 音频 ======================
    video_path = download_youtube_audio(youtube_url)

    # ====================== 4. 获取总时长 ======================
    try:
        dur_cmd = [
            'ffprobe', '-v', 'error', '-show_entries',
            'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1',
            video_path
        ]
        total_dur = float(subprocess.check_output(dur_cmd).decode().strip())
        print(f"🎵 音频总时长: {total_dur/60:.1f} 分钟")
    except Exception as e:
        print("❌ 获取时长失败，请确保 ffmpeg 已安装并在 PATH 中")
        sys.exit(1)

    # ====================== 5. 先转成完整 FLAC ======================
    full_audio = "full_album.flac"
    print("🔄 正在把源音频转为完整 FLAC（无损转换，确保 0 二次音质损失）...")
    convert_cmd = [
        'ffmpeg', '-y', '-i', video_path,
        '-vn', '-acodec', 'flac',  
        full_audio
    ]
    subprocess.run(convert_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✅ 完整 FLAC 生成完成")

    # ====================== 6. 逐首裁剪 ======================
    starts = [time_to_seconds(t["start"]) for t in tracks]
    ends = starts[1:] + [total_dur]

    for i, track in enumerate(tracks):
        song = track["song"]
        start_sec = starts[i]
        duration = ends[i] - start_sec

        if duration <= 1: 
            print(f"⚠️ 跳过 {song}（时长太短）")
            continue

        safe_name = re.sub(r'[<>:"/\\|?*]', '_', song).strip()
        
        output_file = f"{safe_name}.m4a"  

        print(f"✂️  {track['num']:02d} {song}  →  {output_file}  ({start_sec/60:.1f}min → {duration/60:.1f}min)")

        trim_cmd = [
            'ffmpeg', '-y',
            '-ss', str(start_sec),
            '-i', full_audio,
            '-t', str(duration),
            '-c:a', 'aac',            
            '-b:a', '320k',           
            output_file
        ]

        try:
            subprocess.run(trim_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"   ✅ 保存成功 → {output_file}")
        except subprocess.CalledProcessError:
            print(f"   ❌ {output_file} 处理失败")

    # ====================== 7. 清理临时文件 ======================
    print("🧹 正在清理临时文件...")
    try:
        if os.path.exists(full_audio):
            os.remove(full_audio)
        if os.path.exists(video_path):
            os.remove(video_path)
    except Exception as e:
        print(f"⚠️ 清理临时文件失败: {e}")

    print("\n🎉 全部完成！所有歌曲已按纯歌名保存为高音质 m4a 文件。")
