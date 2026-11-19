import argparse
from collections import deque
from pathlib import Path
from PIL import Image


def is_similar_color(c1, c2, tolerance):
    """判断两种颜色（RGBA或RGB）在给定容差下是否相似"""
    return all(abs(c1[i] - c2[i]) <= tolerance for i in range(min(len(c1), len(c2), 3)))


def remove_background_bfs(
    image_path, output_path="output.png", start_corner="top-left", tolerance=10
):
    input_path = Path(image_path)
    if not input_path.exists():
        print(f"错误: 找不到文件 {image_path}")
        return

    # 确定输出文件路径：保存至输入文件所在的文件夹
    input_dir = input_path.parent
    out_path = Path(output_path) if output_path else Path("output.png")
    if not out_path.is_absolute():
        out_path = input_dir / out_path

    # 打开图片并转换为 RGBA 模式
    img = Image.open(input_path).convert("RGBA")
    width, height = img.size
    pixels = img.load()

    # 根据传入的参数确定起始角落的坐标
    corners = {
        "top-left": (0, 0),
        "top-right": (width - 1, 0),
        "bottom-left": (0, height - 1),
        "bottom-right": (width - 1, height - 1),
    }

    start_x, start_y = corners.get(start_corner, (0, 0))
    bg_color = pixels[start_x, start_y]

    # 初始化 BFS 队列与访问标记
    queue = deque([(start_x, start_y)])
    visited = set([(start_x, start_y)])

    # 4方向偏移量（上下左右）
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    # 开始 BFS 漫水填充
    while queue:
        x, y = queue.popleft()

        # 将当前背景像素设为完全透明 (R, G, B, 0)
        r, g, b, _ = pixels[x, y]
        pixels[x, y] = (r, g, b, 0)

        # 遍历邻居像素
        for dx, dy in directions:
            nx, ny = x + dx, y + dy

            # 确保邻居在图片边界内且未被访问过
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in visited:
                current_color = pixels[nx, ny]

                # 如果邻居颜色与起始背景色在容差范围内，则判定为背景
                if is_similar_color(bg_color, current_color, tolerance):
                    visited.add((nx, ny))
                    queue.append((nx, ny))

    # 保存结果为 PNG
    img.save(str(out_path), "PNG")
    print(f"成功导出透明背景图像至: {out_path}")


def main():
    parser = argparse.ArgumentParser(
        description="使用 BFS 算法将纯色背景图像转换为透明 PNG"
    )

    parser.add_argument("input", help="输入图像路径")
    parser.add_argument(
        "-o",
        "--output",
        default="output.png",
        help="输出 PNG 图像路径 (默认: 输入文件所在文件夹下的 output.png)",
    )
    parser.add_argument(
        "-c",
        "--corner",
        choices=["top-left", "top-right", "bottom-left", "bottom-right"],
        default="top-left",
        help="作为背景色基准的起始角落 (默认: top-left)",
    )
    parser.add_argument(
        "-t",
        "--tolerance",
        type=int,
        default=10,
        help="颜色匹配容差 0-255，值越大容许的色差越高 (默认: 10)",
    )

    args = parser.parse_args()

    remove_background_bfs(args.input, args.output, args.corner, args.tolerance)


if __name__ == "__main__":
    main()