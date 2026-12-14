import argparse
import os
import sys
import numpy as np
import pretty_midi
import soundfile as sf


def add_tracks(target_pm, source_pm, label, program_override=None):
    for i, inst in enumerate(source_pm.instruments):
        program = (
            program_override
            if (program_override is not None and not inst.is_drum)
            else inst.program
        )
        new_inst = pretty_midi.Instrument(
            program=program,
            is_drum=inst.is_drum,
            name=f"{label}_{i + 1}",
        )
        new_inst.notes = list(inst.notes)
        new_inst.pitch_bends = list(inst.pitch_bends)
        new_inst.control_changes = list(inst.control_changes)
        target_pm.instruments.append(new_inst)


def main():
    parser = argparse.ArgumentParser(
        description="将两个 MIDI 文件（如人声与器乐）合并为双轨 MIDI，并可生成试听音频。"
    )
    parser.add_argument("midi_a", help="第一个 MIDI 文件（如人声）")
    parser.add_argument("midi_b", help="第二个 MIDI 文件（如器乐）")
    parser.add_argument(
        "-o", "--output", default="merged.mid", help="输出 MIDI 路径（默认: merged.mid）"
    )
    parser.add_argument("--name-a", default="Vocals", help="第一轨名称（默认: Vocals）")
    parser.add_argument("--name-b", default="Instrument", help="第二轨名称（默认: Instrument）")
    parser.add_argument(
        "--program-a", type=int, default=0, help="第一轨 GM 音色编号（默认: 0 钢琴）"
    )
    parser.add_argument(
        "--program-b", type=int, default=24, help="第二轨 GM 音色编号（默认: 24 尼龙吉他）"
    )
    parser.add_argument(
        "--no-sonify", action="store_true", help="不生成同名 .wav 试听音频（默认会生成）"
    )
    args = parser.parse_args()

    for path in (args.midi_a, args.midi_b):
        if not os.path.isfile(path):
            print(f"错误：找不到 MIDI 文件 '{path}'", file=sys.stderr)
            sys.exit(1)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)

    pm_a = pretty_midi.PrettyMIDI(args.midi_a)
    pm_b = pretty_midi.PrettyMIDI(args.midi_b)

    merged = pretty_midi.PrettyMIDI()
    add_tracks(merged, pm_a, args.name_a, args.program_a)
    add_tracks(merged, pm_b, args.name_b, args.program_b)
    merged.write(args.output)
    print(f"[+] 已保存合并 MIDI: {args.output} (共 {len(merged.instruments)} 轨)")

    if not args.no_sonify:
        wav_path = os.path.splitext(args.output)[0] + ".wav"
        audio = merged.synthesize(fs=44100)
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * 0.9
        sf.write(wav_path, audio.astype(np.float32), 44100)
        print(f"[+] 已保存试听音频: {wav_path}")


if __name__ == "__main__":
    main()
