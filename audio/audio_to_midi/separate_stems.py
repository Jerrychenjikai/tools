import argparse
import os
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(
        description="使用 Demucs 将歌曲分离为人声与器乐音轨。"
    )
    parser.add_argument("input_audio", help="输入音频文件路径（如 .mp3, .m4a, .wav）")
    parser.add_argument(
        "-o", "--output-dir", default="./separated", help="输出目录（默认: ./separated）"
    )
    parser.add_argument(
        "--mode",
        choices=["4stems", "2stems"],
        default="4stems",
        help="分离模式: 4stems (vocals/drums/bass/other，默认) 或 2stems (vocals/no_vocals)",
    )
    parser.add_argument(
        "-m", "--model", default="htdemucs", help="Demucs 模型名称（默认: htdemucs）"
    )
    args = parser.parse_args()

    if not os.path.isfile(args.input_audio):
        print(f"错误：找不到输入文件 '{args.input_audio}'", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    cmd = [sys.executable, "-m", "demucs", "-n", args.model, "-o", args.output_dir]
    if args.mode == "2stems":
        cmd.append("--two-stems=vocals")
    cmd.append(args.input_audio)

    env = os.environ.copy()
    if "/opt/homebrew/bin" not in env.get("PATH", ""):
        env["PATH"] = f"/opt/homebrew/bin:{env.get('PATH', '')}"

    print(f"[*] 正在分离音轨 ({args.mode}, 模型: {args.model}): {args.input_audio}")
    try:
        subprocess.run(cmd, env=env, check=True)
    except subprocess.CalledProcessError:
        print("[-] Demucs 分离失败，请确认当前 Python 环境已安装 demucs 且已安装 ffmpeg。", file=sys.stderr)
        sys.exit(1)

    track_name = os.path.splitext(os.path.basename(args.input_audio))[0]
    stem_dir = os.path.join(args.output_dir, args.model, track_name)
    print(f"[+] 分离完成！音轨目录: {stem_dir}")
    if os.path.isdir(stem_dir):
        for fname in sorted(os.listdir(stem_dir)):
            print(f"    - {os.path.join(stem_dir, fname)}")


if __name__ == "__main__":
    main()
