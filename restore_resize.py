import os
import re
import argparse
from PIL import Image

def restore_images_from_log_text(log_text):
    # 正则表达式匹配日志中的文件路径、原始宽度和原始高度
    pattern = re.compile(r"✅\s*已处理:\s*(.+?)\s*\((\d+)x(\d+)\s*->\s*\d+x\d+\)")
    matches = pattern.findall(log_text)

    if not matches:
        print("❌ 未提取到任何有效处理记录，请检查日志文本格式！")
        return

    print(f"🔍 解析到 {len(matches)} 条修改记录，开始逆向还原尺寸...\n")

    success_count = 0
    skip_count = 0
    fail_count = 0

    for file_path, orig_w_str, orig_h_str in matches:
        orig_w, orig_h = int(orig_w_str), int(orig_h_str)

        if not os.path.exists(file_path):
            print(f"⚠️ 文件不存在，跳过: {file_path}")
            fail_count += 1
            continue

        try:
            with Image.open(file_path) as img:
                curr_w, curr_h = img.size
                if curr_w == orig_w and curr_h == orig_h:
                    print(f"⏩ 已经是原始尺寸，跳过: {file_path}")
                    skip_count += 1
                    continue

                # 如果是 Android .9.png 图像，建议采用 NEAREST 临近插值保护 1px 黑线，其他图片用 LANCZOS
                resample_mode = Image.Resampling.NEAREST if file_path.endswith('.9.png') else Image.Resampling.LANCZOS

                resized_img = img.resize((orig_w, orig_h), resample_mode)
                resized_img.save(file_path)
                print(f"✅ 已还原尺寸: {file_path} ({curr_w}x{curr_h} -> {orig_w}x{orig_h})")
                success_count += 1

        except Exception as e:
            print(f"❌ 还原失败 {file_path}: {e}")
            fail_count += 1

    print(f"\n🎉 处理完毕！成功还原: {success_count}，跳过: {skip_count}，失败/不存在: {fail_count}")


def main():
    parser = argparse.ArgumentParser(description="根据处理日志将被误扩大的图片精确还原回原始分辨率")
    parser.add_argument("-f", "--file", type=str, help="包含日志内容的 txt 文件路径")

    args = parser.parse_args()

    if args.file:
        if os.path.exists(args.file):
            with open(args.file, "r", encoding="utf-8") as f:
                log_content = f.read()
            restore_images_from_log_text(log_content)
        else:
            print(f"❌ 日志文件未找到: {args.file}")
    else:
        # 如果未指定 -f，则默认使用上面复制的控制台日志
        print("未指定日志文件 (-f)，使用内置的打印日志记录进行还原...")
        restore_images_from_log_text(EMBEDDED_LOG_TEXT)


# 默认嵌入你本次执行产生的文本日志
EMBEDDED_LOG_TEXT = """
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xxxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-xxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-mdpi-v17/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-xhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-xxxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-mdpi-v4/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-hdpi-v4/abc_switch_track_mtrl_alpha.9.png (37x27 -> 2732x2048)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-hdpi-v4/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/esp_provisioning_wifi/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-hdpi-v17/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xxxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-xxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-mdpi-v17/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-xhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-xxxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-mdpi-v4/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-hdpi-v4/abc_switch_track_mtrl_alpha.9.png (37x27 -> 2732x2048)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-hdpi-v4/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/usb_measurement/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-hdpi-v17/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-ldrtl-xxxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-xxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-ldrtl-mdpi-v17/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-ldrtl-xxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-xhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-xxxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-ldrtl-xhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-mdpi-v4/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-hdpi-v4/abc_switch_track_mtrl_alpha.9.png (37x27 -> 2732x2048)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-hdpi-v4/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/app/intermediates/merged-not-compiled-resources/release/drawable-ldrtl-hdpi-v17/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xxxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-xxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-mdpi-v17/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xxhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (56x74 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-xhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-xxxhdpi-v4/abc_spinner_mtrl_am_alpha.9.png (74x98 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-xhdpi-v17/abc_spinner_mtrl_am_alpha.9.png (38x50 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-mdpi-v4/abc_spinner_mtrl_am_alpha.9.png (20x26 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-hdpi-v4/abc_switch_track_mtrl_alpha.9.png (37x27 -> 2732x2048)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-hdpi-v4/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/drink_water/build/shared_preferences_android/intermediates/merged_res/release/mergeReleaseResources/drawable-ldrtl-hdpi-v17/abc_spinner_mtrl_am_alpha.9.png (29x38 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/Photos Library.photoslibrary/resources/derivatives/8/85025A5B-2783-40DB-BAC2-48E43CFEB62F_1_105_c.jpeg (768x1024 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/Photos Library.photoslibrary/resources/derivatives/masters/8/85025A5B-2783-40DB-BAC2-48E43CFEB62F_4_5005_c.jpeg (360x480 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/61/6141e88a2ae1cbe3354fd359ccf0f6fe.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/61/616e9a177601468482e84bdb2d33bf29.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/61/616d7c1fafd90aae2f294208daf93da9.jpg (2432x1824 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/0d/0df4b48323ad824f09986682d10bfb06.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/95/959025db085e6d37dc487ade25caecc1.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/95/95c4e16accb5fc3756e1496cc71c9280.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/95/952cc788dc1895611c43e53fa00cc3b6.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/95/957530a62df138d2f08d004f05fb42b6.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/92/92e5fd117b31d35c598f02f0ceadb9d8.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/92/920ba9b0c3bfccdd90e008e4f0768284.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/0c/0c37cfd54ab5e8d307fdd17454304873.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/0c/0c1d9b12f7565a35e2cc16d63151ee1e.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/66/66fa15a44e6042a1ba4986e503f70137.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3e/3ee84c80e85b2f68686f9f41792c2c77.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3e/3ef461b994da38d7561d695ef85d758f.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3e/3e305519c2cf58c4502514a3b4c226f6.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/50/506f6500d90bffba53872e3680d7fc6f.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/57/57d268ec5f3d3870e7fda7f0eeab11d0.jpg (2368x1776 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3b/3b79b0c92d4bdc2f132c7ed377fbb3b6.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/6f/6f9fc22635ef557ed71e531996741a89.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/6f/6f672d38551c5768c818b77fa32d40a4.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/03/03f0b80c06e8a8e007377a0ff87f64b8.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9b/9b583889faf30a67a7914e130b84bb68.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9b/9be07f7c93a9823593a8f0c667bb3382.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9e/9ee2d221ffe9678d156da713b5cbe657.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9e/9e227930301cbe41076c2455d693fa55.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9e/9e1fc2229ca9aa4f36063d338d494fba.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9e/9e5d84acd98bf7c34dc4cd7f8d0b73d6.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/04/0403cfe1e50ca530eab3b263ff336d09.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/04/048455ee7aaa7b32c724bac8aab1c246.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/04/0440441a1ca70ef8086b0e2e33ec769e.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/04/047d57c35ca7837e5554c4bc4f967260.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/04/04fddc6e5d47120452624be7f780659a.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/6a/6af3ea65f4d9c37e9ba5e2fa1a50475e.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/35/35058dd904927179a1961b5c823ce846.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/35/354511acdabdc661c6c0d86fe58cb69b.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/69/697c31e5d275909980970eddb9bdb469.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/69/696daf5450d9b329a02b48363ebb6fb3.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/69/697e217aa68b180a4ec49dc2326be44b.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/69/6921a828ddc3bcc968b5c275c202e6a4.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/69/694a562f380e18198422057ff8afb582.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3c/3c3e21c63f8665ee8d5637a13389d80e.jpg (2432x1824 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3c/3c9f71d72c83c0e076b8c4b4e2cdf452.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/56/560a1779344d6c6e452424119f5fcdda.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/56/5697ef1f640e0899923cae8bb3953334.jpg (2432x1824 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/51/511eff7cac735d3170c723bdff7a575b.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3d/3d186e88b446d36c222f5b3104a97ac1.jpg (2368x1776 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/3d/3d275f435938c74ba54b8d07647fa6b3.jpg (2368x1776 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/58/58a819fd4de25058798ea4c4881215ec.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/58/58ede186d4ca60a9f54009387384d1f0.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/58/58da02d4e4a8bad56f42654ff79e22f7.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/67/679d4327dd1b16d411afbc2978c46e17.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/67/679b0989df087430fbec8735e8f41b45.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/0b/0b8ba75b36526748a84a5e811ae2480f.jpg (192x256 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/0b/0b5518d36f44612c6e1bba4ac1492f1b.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/93/93ddd4573df9fdcc3156329055f0e49d.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/93/932482c6bd497d8cca03a5d7a75d88c2.jpg (2368x1776 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/94/9419e6731affc18bf73effde7edada3f.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/60/6076b946c964db790462780bdc19875f.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/60/60a6c35591709ca526af22f4e7853c96.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/60/60f2594b006dde482d4bb766b77d3dfe.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/60/60b701aab29773f392659af940f2281c.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/34/34b35f910ba7bf72a0dd34225fc0088c.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/34/349fb50cc6e7dc3324e25d1ec7914d83.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/34/344a01543f861f13993184254ec57b3d.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/34/34bc42f401f5828dd2c99773ece154aa.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/5a/5aaecbe989caaa04f074f7b1cd659115.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/5a/5a4a3856fb26f22096243b782493b818.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/5a/5ad36b4545b43341c0671daefc0c8937.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/33/338726c2ea19f1625a65edba8477b99a.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/05/05b1ae0234d88e03205d9cb2c2fbbed6.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/05/05421edd3e9d4b69dc6c938cf0162789.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9d/9d66845406baed4e9995eabb041367da.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9d/9d4b6d11645a7a7c638a9370a2e68de7.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9c/9c81cc6e5fa54c2f7fd3cfbc9154a7e5.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9c/9c866086bf0a6382871d9ce3039d87d5.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/9c/9cc21ecae3eaac09e2ccb6647813951a.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/02/02ce993b9f1b4698ce32270019b242f2.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/02/02c4916d1df6055aadef57e13a5ab4cd.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/02/02dafca0a4d78d7a6be4e83bc0a3bddc.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/02/022316c9f0fba3666261e2269237dbc7.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a4/a4309bc4da64000454d41410b71a7847.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a4/a456f8076bdf73f7129805fcc1d0a271.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a3/a3c20b7efb732318778ce42e9f567c2c.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a3/a304a54b67f221e3b61d57f9a92155e6.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a3/a3b2fcea25bcc3e437e0bb05a6766591.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b5/b5c090b8d0ac96160d4be1e526fbe613.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b5/b5f83e93c6c476cf0a3b5c91a6f820ac.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b2/b26be67a76def347dd30c84f41d89a02.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d9/d90c0d23aa9961bcddce1e4cd928cf73.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d9/d9d8298edb1b419ba98e7dcf2cdf8c44.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ac/acf9899dfacd0f7330e27785504b6dee.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ad/ad045ed7db550eead01fe5987392db55.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ad/adf5ed37fbc824d0eb3ed279b48f22f9.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bb/bb8fac153007d4f6bd5a47de7e83a01a.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bb/bbf9f7c6d87457d8cf86eaa2338de2aa.jpg (2432x1824 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d7/d7dd5aa473d027dcd32c93d68715d141.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d7/d7fb93d134508591a9003eb6cca402ba.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/be/be0e4ecce5fe35cb08085aa0caa8b95d.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/be/be46557cadadc1962b1208e96deb0fb9.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b3/b3e6c79dc47821aa6004c001ec7e922f.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b3/b3946a0a284d2e01d4392f963b4ef0d1.jpg (192x256 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b3/b31bba34520d773574fa010d59439d3c.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/df/df186c10e9feccded2c3f1590501cb67.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/df/df2d429a7e0918107314da1fd055a00f.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/da/da1d9bb5d8a5f48e2483c27daef02537.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b4/b47514d1d953ba2568b1d347e48cfc74.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/b4/b4dc1d8df1b0e51257e4f49ec730c291.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a2/a2b144fb271acddc957d3921968d7a03.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/a2/a256c7f3d23ec3315b7f1ef0445255d0.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bd/bd501e3cc5ebde18597adce942279474.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bd/bdb0abcaa49b8ee5c745439a55973ca9.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bd/bd53d410a252d37f493db5664a90fde7.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d1/d1e1d356b48a3031f05afea06d34106c.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d1/d1f95646d2fb5e0e0617d9f80f7e0315.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d1/d1ea934241c5bf3313d4bc0c94e1806c.jpg (2432x1824 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d6/d671ccfffe8fb9de48f3d4834877a125.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/d6/d69212d1d850308a8116bc7a1847f91a.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bc/bc14f12ec4aba5e6f3c0f507083b0699.jpg (1344x1792 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bc/bc3bdff38063a8d49f7f590855236ac9.jpg (960x1280 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bc/bc27454c899fa2e8a3434d370a289a2d.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bc/bc900747b1cc62fcf3be6feab2e83eb1.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/bc/bc97f5cdfb539a6e576cbb31e907ca5f.jpg (1024x768 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ae/ae12dc487f72e250cb8e57e33f647f4b.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ae/ae29b1ed42d633d2c5c62b5509f8a0d4.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ae/aeba302ce0d7166c74a0febc336e1c4f.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ae/aeed15f7a7238addfef0cf01082149ab.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ae/ae362c9cd395835fa04b56b83ba56957.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ab/ab12e39366611b82cbac8be99c02f582.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/ab/ab35ef1e1dd350201834a6b444a3ec2e.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/e5/e58d02523f874b19cfde815768eb28d7.jpg (512x384 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/e5/e59a704f5069fe5616cc92772b0418ad.jpg (2368x1776 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/e5/e55e02d575d4510dca8c4432fa28243b.jpg (1104x1472 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/e5/e52974d61ea1f62b004a8276267dbf6a.jpg (384x512 -> 2048x2732)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/e2/e2bd3bdc4a456806f3a767f958d7fdd7.jpg (1280x960 -> 2732x2048)
✅ 已处理: /Users/Jikai/Pictures/LightCraft Library/thumbs/e2/e263be03319bd5dce438d895dc2d1ac8.jpg (512x384 -> 2732x2048)
"""

if __name__ == "__main__":
    main()