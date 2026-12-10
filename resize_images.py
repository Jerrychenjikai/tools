import os
import argparse
from PIL import Image, UnidentifiedImageError, ImageOps

# 目标分辨率列表 (宽, 高)
TARGET_RESOLUTIONS = [
    (2732, 2048),
    (2622, 1206),
    (2880, 1800),
    (3840, 1646),
]

# 支持的常见图片后缀名（Pillow 实际支持更多，这里用于快速过滤非图片文件）
SUPPORTED_EXTENSIONS = (
    '.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.tif', '.heic'
)

def get_aspect_ratio(width, height):
    """计算长宽比，始终用长边除以短边以便于统一比较"""
    return max(width, height) / min(width, height)

def parse_custom_resolution(res_str):
    """解析自定义分辨率输入，例如 '1920x1080'"""
    try:
        w, h = map(int, res_str.lower().split('x'))
        return w, h
    except ValueError:
        raise argparse.ArgumentTypeError("自定义比例格式错误，应为 WxH，例如 1920x1080")

def build_targets(custom_resolution=None):
    """构建预设分辨率目标列表；自定义模式下返回空列表。"""
    if custom_resolution:
        return []
    return [
        {
            'ratio': get_aspect_ratio(w, h),
            'long_side': max(w, h),
            'short_side': min(w, h),
        }
        for w, h in TARGET_RESOLUTIONS
    ]


def plan_resize(file_path, targets, tolerance, custom_resolution=None):
    """检查单张图片是否需要 resize，需要则返回调整方案，否则返回 None。"""
    try:
        # Pillow 的 Image.open 会自动识别格式，不依赖后缀名
        with Image.open(file_path) as img:
            orig_w, orig_h = img.size
            orig_ratio = get_aspect_ratio(orig_w, orig_h)

            if custom_resolution:
                cw, ch = custom_resolution
                # 自动适应原图的横竖方向，避免把竖图裁成横图
                if orig_w >= orig_h:
                    new_w, new_h = max(cw, ch), min(cw, ch)
                else:
                    new_w, new_h = min(cw, ch), max(cw, ch)
                mode = 'fit'
            else:
                matched_target = next(
                    (t for t in targets if abs(orig_ratio - t['ratio']) <= tolerance),
                    None,
                )
                if not matched_target:
                    return None
                if orig_w >= orig_h:
                    new_w, new_h = matched_target['long_side'], matched_target['short_side']
                else:
                    new_w, new_h = matched_target['short_side'], matched_target['long_side']
                mode = 'resize'

            if orig_w == new_w and orig_h == new_h:
                return None

            return {
                'file_path': file_path,
                'orig_size': (orig_w, orig_h),
                'new_size': (new_w, new_h),
                'mode': mode,
            }
    except UnidentifiedImageError:
        # 如果文件后缀名是图片，但内容损坏或格式不被 Pillow 支持，跳过
        return None
    except Exception as e:
        print(f"❌ 读取文件 {file_path} 时出错: {e}")
        return None


def apply_resize(plan):
    """根据调整方案真正执行 resize 并覆盖原文件。"""
    file_path = plan['file_path']
    orig_w, orig_h = plan['orig_size']
    new_w, new_h = plan['new_size']

    try:
        with Image.open(file_path) as img:
            if plan['mode'] == 'fit':
                # ImageOps.fit 会自动进行“居中裁切 + 缩放”以填满目标尺寸
                resized_img = ImageOps.fit(img, (new_w, new_h), Image.Resampling.LANCZOS)
                action_label = "已强制裁切缩放"
            else:
                # 进行无损/抗锯齿缩放
                resized_img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                action_label = "已处理"

            # 覆盖原文件（保存在原文件所在文件夹）
            resized_img.save(file_path)
            print(f"✅ {action_label}: {file_path} ({orig_w}x{orig_h} -> {new_w}x{new_h})")
    except Exception as e:
        print(f"❌ 处理文件 {file_path} 时出错: {e}")


def collect_plans(directory, targets, tolerance, custom_resolution=None):
    """只扫描当前文件夹下的图片文件（不递归子文件夹），收集所有需要 resize 的方案。"""
    plans = []
    for file in sorted(os.listdir(directory)):
        file_path = os.path.join(directory, file)
        if not os.path.isfile(file_path):
            continue
        # 后缀名初步过滤：忽略隐藏文件或非图片文件
        if not file.lower().endswith(SUPPORTED_EXTENSIONS):
            continue

        plan = plan_resize(file_path, targets, tolerance, custom_resolution)
        if plan:
            plans.append(plan)
    return plans


def confirm_resize(plans):
    """打印所有即将被 resize 的图片并向用户确认是否覆盖。"""
    print(f"\n以下 {len(plans)} 张图片将被 resize 并覆盖原文件:")
    for plan in plans:
        orig_w, orig_h = plan['orig_size']
        new_w, new_h = plan['new_size']
        print(f"  - {plan['file_path']} ({orig_w}x{orig_h} -> {new_w}x{new_h})")

    try:
        answer = input("\n是否真的要 resize 并覆盖这些图片？(y/N): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    return answer in ('y', 'yes')


def main():
    parser = argparse.ArgumentParser(description="根据特定比例批量调整各种格式图片的分辨率。")
    parser.add_argument("folder_path", type=str, help="要处理的图片文件夹路径或图片文件路径")
    parser.add_argument("-t", "--tolerance", type=float, default=0.05,
                        help="长宽比匹配的容差，默认值为 0.05")
    parser.add_argument("-c", "--custom", type=parse_custom_resolution, default=None,
                        help="输入自定义的比例和分辨率 (如 1920x1080)。指定后，所有图片将被强制居中裁切并放大到该尺寸。")

    args = parser.parse_args()
    targets = build_targets(args.custom)

    if os.path.isfile(args.folder_path):
        print(f"开始检查单个文件: {args.folder_path}")
        plan = plan_resize(args.folder_path, targets, args.tolerance, args.custom)
        plans = [plan] if plan else []
    elif os.path.isdir(args.folder_path):
        print(f"开始扫描当前文件夹（不递归）: {args.folder_path}")
        if args.custom:
            print(f"模式: 自定义强制裁切，目标尺寸为 {args.custom[0]}x{args.custom[1]} (自动适应横竖)")
        else:
            print(f"模式: 预设分辨率匹配，容差 {args.tolerance}")
        plans = collect_plans(args.folder_path, targets, args.tolerance, args.custom)
    else:
        print(f"错误: 路径 '{args.folder_path}' 不存在。")
        return

    if not plans:
        print("没有需要 resize 的图片。")
        return

    if not confirm_resize(plans):
        print("已取消操作，未修改任何图片。")
        return

    for plan in plans:
        apply_resize(plan)

    print("处理完成！")

if __name__ == "__main__":
    main()