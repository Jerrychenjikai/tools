import argparse
import os
import sys

PRESETS = {
    "vocals": {
        "onset_threshold": 0.65,
        "frame_threshold": 0.40,
        "minimum_note_length": 120.0,
        "minimum_frequency": 80.0,
        "maximum_frequency": 1200.0,
    },
    "instrument": {
        "onset_threshold": 0.55,
        "frame_threshold": 0.35,
        "minimum_note_length": 80.0,
        "minimum_frequency": 180.0,
        "maximum_frequency": 1400.0,
    },
}


def main():
    parser = argparse.ArgumentParser(
        description="使用 Basic Pitch 将人声或器乐音频转换为 MIDI 并生成试听音频。"
    )
    parser.add_argument("input_audio", help="输入音频文件路径（如 vocals.wav 或 other.wav）")
    parser.add_argument(
        "-t",
        "--type",
        dest="audio_type",
        choices=list(PRESETS.keys()),
        required=True,
        help="音频类型：vocals（人声）或 instrument（器乐，如尤克里里）",
    )
    parser.add_argument(
        "-o", "--output-dir", default=".", help="输出目录（默认: 当前目录）"
    )
    parser.add_argument(
        "--no-sonify", action="store_true", help="不生成 .wav 试听音频（默认会生成）"
    )
    parser.add_argument(
        "--overwrite", action="store_true", help="若输出文件已存在则覆盖"
    )
    parser.add_argument("--onset-threshold", type=float, help="覆盖起音阈值 (0~1)")
    parser.add_argument("--frame-threshold", type=float, help="覆盖持续阈值 (0~1)")
    parser.add_argument("--min-note-length", type=float, help="覆盖最短音符时长 (ms)")
    parser.add_argument("--min-freq", type=float, help="覆盖最低频率 (Hz)")
    parser.add_argument("--max-freq", type=float, help="覆盖最高频率 (Hz)")
    args = parser.parse_args()

    if not os.path.isfile(args.input_audio):
        print(f"错误：找不到输入文件 '{args.input_audio}'", file=sys.stderr)
        sys.exit(1)

    if "/opt/homebrew/bin" not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"/opt/homebrew/bin:{os.environ.get('PATH', '')}"

    from basic_pitch import ICASSP_2022_MODEL_PATH
    from basic_pitch.inference import predict_and_save

    params = PRESETS[args.audio_type].copy()
    if args.onset_threshold is not None:
        params["onset_threshold"] = args.onset_threshold
    if args.frame_threshold is not None:
        params["frame_threshold"] = args.frame_threshold
    if args.min_note_length is not None:
        params["minimum_note_length"] = args.min_note_length
    if args.min_freq is not None:
        params["minimum_frequency"] = args.min_freq
    if args.max_freq is not None:
        params["maximum_frequency"] = args.max_freq

    os.makedirs(args.output_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(args.input_audio))[0]
    expected_mid = os.path.join(args.output_dir, f"{base}_basic_pitch.mid")
    expected_wav = os.path.join(args.output_dir, f"{base}_basic_pitch.wav")

    if args.overwrite:
        for path in (expected_mid, expected_wav):
            if os.path.exists(path):
                os.remove(path)

    print(f"[*] 模式: {args.audio_type} | 参数: {params}")
    predict_and_save(
        audio_path_list=[args.input_audio],
        output_directory=args.output_dir,
        save_midi=True,
        sonify_midi=not args.no_sonify,
        save_model_outputs=False,
        save_notes=False,
        model_or_model_path=ICASSP_2022_MODEL_PATH,
        **params,
    )
    print(f"[+] 完成！MIDI: {expected_mid}")
    if not args.no_sonify:
        print(f"[+] 试听音频: {expected_wav}")


if __name__ == "__main__":
    main()
