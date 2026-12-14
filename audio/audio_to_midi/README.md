# Audio to MIDI 工作流工具

基于 `demucs` + `basic-pitch` + `pretty_midi`，提供 3 个独立的命令行脚本。
运行前请使用已安装上述依赖的 Python 环境（例如 `/Users/Jikai/.gemini/antigravity/scratch/basic_pitch_env/bin/python3`）。

## 1. 分离人声与器乐 (`separate_stems.py`)

```bash
# 默认 4 轨分离（生成 vocals.wav, drums.wav, bass.wav, other.wav）
python separate_stems.py song.m4a -o ./separated

# 若只需人声与伴奏两轨
python separate_stems.py song.m4a -o ./separated --mode 2stems
```

## 2. 人声/器乐分别转 MIDI 与试听 (`audio_to_midi.py`)

内置两套调优参数：
- `vocals`：`onset=0.65, frame=0.40, min_len=120ms, freq=80~1200Hz`（完整保留低音且减少长音切碎）
- `instrument`：`onset=0.55, frame=0.35, min_len=80ms, freq=180~1400Hz`（适合尤克里里等弹拨乐器）

```bash
# 转换人声
python audio_to_midi.py ./separated/htdemucs/song/vocals.wav -t vocals -o ./midi_out --overwrite

# 转换器乐（尤克里里）
python audio_to_midi.py ./separated/htdemucs/song/other.wav -t instrument -o ./midi_out --overwrite
```

## 3. 合并双轨 MIDI 并生成试听 (`merge_midi.py`)

```bash
python merge_midi.py ./midi_out/vocals_basic_pitch.mid ./midi_out/other_basic_pitch.mid -o ./merged.mid
```
