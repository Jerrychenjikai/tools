#!/usr/bin/env python3
import os
import sys
import argparse
from pathlib import Path
import tempfile
from PIL import Image, ImageEnhance, ImageFilter
import img2pdf

# 支持处理的常见图片后缀
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp'}

def process_image_to_scanned_look(img_path):
    """
    对图片进行处理，模拟扫描仪效果：
    1. 转灰度图
    2. 增强对比度
    3. 适当锐化/高光压制，突出文字
    """
    with Image.open(img_path) as img:
        # 转为 RGB/L 模式（防止 RGBA 转换为 PDF 时报错）
        gray = img.convert('L')
        
        # 1. 稍微增强锐度，使文本边缘清晰
        sharpened = gray.filter(ImageFilter.SHARPEN)
        
        # 2. 增强对比度（系数 > 1.0）
        enhancer = ImageEnhance.Contrast(sharpened)
        enhanced = enhancer.enhance(1.8)
        
        # 3. 增强亮度（稍微拔高白背景）
        brightener = ImageEnhance.Brightness(enhanced)
        final_img = brightener.enhance(1.1)
        
        return final_img

def scan_folder_to_pdf(folder_path, output_pdf_path="output.pdf"):
    target = Path(folder_path)
    
    if target.is_file():
        if target.suffix.lower() not in IMAGE_EXTENSIONS:
            print(f"错误: 文件 '{folder_path}' 不是受支持的图片格式！", file=sys.stderr)
            sys.exit(1)
        target_dir = target.parent
        image_files = [target]
    elif target.is_dir():
        target_dir = target
        # 扫描非递归文件，仅提取图片格式
        image_files = [
            f for f in target.iterdir()
            if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
        ]
    else:
        print(f"错误: 路径 '{folder_path}' 不是有效的文件夹或图片文件！", file=sys.stderr)
        sys.exit(1)
        
    if not image_files:
        print(f"提示: 文件夹 '{folder_path}' 内未查找到图片文件。")
        return

    # 按文件名 (字典序) 排序
    image_files.sort(key=lambda x: x.name)
    print(f"找到 {len(image_files)} 张图片，准备按字典序合成...")

    # 确定输出文件路径：保存至输入文件所在的文件夹
    out_path = Path(output_pdf_path) if output_pdf_path else Path("output.pdf")
    if not out_path.is_absolute():
        out_path = target_dir / out_path

    # 使用临时文件夹存放处理完的图片
    with tempfile.TemporaryDirectory() as temp_dir:
        processed_paths = []
        for index, img_path in enumerate(image_files, start=1):
            print(f"[{index}/{len(image_files)}] 处理图片: {img_path.name}")
            processed_img = process_image_to_scanned_look(img_path)
            
            # 存入临时目录
            temp_img_path = Path(temp_dir) / f"temp_{index:04d}.jpg"
            processed_img.save(temp_img_path, format="JPEG", quality=92)
            processed_paths.append(str(temp_img_path))

        # 将所有图片无损合成 PDF
        print(f"正在生成 PDF 文件: {out_path} ...")
        with open(out_path, "wb") as f:
            f.write(img2pdf.convert(processed_paths))
            
    print("完成！PDF 文件已生成。")

def main():
    parser = argparse.ArgumentParser(
        description="扫描文件夹中的图片，增强对比度模拟扫描件质感，并按文件名顺序合成 PDF。"
    )
    parser.add_argument(
        "folder", 
        type=str, 
        help="包含图片的文件夹路径或图片文件路径"
    )
    parser.add_argument(
        "-o", "--output", 
        type=str, 
        default="output.pdf", 
        help="输出 PDF 的文件名或路径 (默认: 输入文件所在文件夹下的 output.pdf)"
    )

    args = parser.parse_args()
    scan_folder_to_pdf(args.folder, args.output)

if __name__ == "__main__":
    main()