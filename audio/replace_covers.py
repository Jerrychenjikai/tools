import os
import sys
import argparse
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC, error
from mutagen.mp4 import MP4, MP4Cover

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def update_audio_covers(image_path):
    # 检查图片是否存在
    if not os.path.isfile(image_path):
        print(f"❌ 错误: 找不到图片文件 '{image_path}'")
        return

    # 获取图片所在的文件夹路径
    target_dir = os.path.dirname(os.path.abspath(image_path))
    print(f"📁 目标文件夹: {target_dir}")

    # 读取图片数据
    try:
        with open(image_path, 'rb') as img_file:
            img_data = img_file.read()
    except Exception as e:
        print(f"❌ 读取图片失败: {e}")
        return

    # 根据后缀名判断 MIME 类型和 M4A 图片格式
    ext = os.path.splitext(image_path)[1].lower()
    if ext in ['.jpg', '.jpeg', '.jfif', '.jiff']:
        mime = 'image/jpeg'
        mp4_format = MP4Cover.FORMAT_JPEG
    elif ext == '.png':
        mime = 'image/png'
        mp4_format = MP4Cover.FORMAT_PNG
    else:
        print("⚠️ 警告: 建议使用 JPG 或 PNG 格式。当前默认设为 JPEG")
        mime = 'image/jpeg'
        mp4_format = MP4Cover.FORMAT_JPEG

    # 扫描该文件夹下的所有 MP3 和 M4A 文件
    audio_files = [f for f in os.listdir(target_dir) if f.lower().endswith(('.mp3', '.m4a'))]
    
    if not audio_files:
        print("📭 未在该文件夹中找到任何 MP3 或 M4A 文件。")
        return

    print(f"🔍 找到 {len(audio_files)} 个音频文件。开始替换封面...\n")
    print("-" * 40)

    # 遍历并处理每一个音频文件
    success_count = 0
    for audio_file in audio_files:
        audio_path = os.path.join(target_dir, audio_file)
        file_ext = audio_file.lower().split('.')[-1]
        
        try:
            if file_ext == 'mp3':
                # ================= 处理 MP3 =================
                audio = MP3(audio_path, ID3=ID3)
                
                # 如果文件完全没有 ID3 标签，则添加一个空标签
                try:
                    audio.add_tags()
                except error:
                    pass # 标签已存在

                # 删除已有的所有图片帧 (APIC)，防止出现多张封面的情况
                audio.tags.delall("APIC")

                # 嵌入新图片
                audio.tags.add(
                    APIC(
                        encoding=3,    # 3 表示使用 UTF-8 编码
                        mime=mime,     # 图片的 MIME 类型
                        type=3,        # 3 表示这是“专辑封面(Front Cover)”
                        desc=u'Cover', # 描述文字
                        data=img_data  # 图片二进制数据
                    )
                )
                
                # 保存修改 (使用 v2.3 版本的 ID3 标签，兼容性最好)
                audio.save(v2_version=3) 

            elif file_ext == 'm4a':
                # ================= 处理 M4A =================
                audio = MP4(audio_path)
                
                # M4A 的封面数据存储在 'covr' 键中，作为一个列表
                audio["covr"] = [
                    MP4Cover(img_data, imageformat=mp4_format)
                ]
                
                audio.save()
            
            print(f"✅ 成功: {audio_file}")
            success_count += 1
            
        except Exception as e:
            print(f"❌ 失败: {audio_file} - 错误原因: {e}")

    print("-" * 40)
    print(f"🎉 处理完成！成功更新 {success_count}/{len(audio_files)} 个文件。")

if __name__ == "__main__":
    # 设置命令行参数解析
    parser = argparse.ArgumentParser(description="扫描指定图片所在的文件夹，并将该文件夹内所有MP3/M4A的封面替换为该图片。")
    parser.add_argument("image", help="用作封面的图片完整路径 (例如: C:\\music\\cover.jpg)")
    args = parser.parse_args()

    update_audio_covers(args.image)
