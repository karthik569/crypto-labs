"""Converts rendered Manim MP4 videos into crisp README-ready GIFs via ffmpeg.

Usage (after rendering scenes with manim):
    python visuals/generate_gifs.py
"""

from pathlib import Path
import subprocess

REPO_ROOT = Path(__file__).resolve().parent.parent
MEDIA_DIR = REPO_ROOT / "media" / "videos" / "manim_scenes"
OUT_DIR = REPO_ROOT / "visuals" / "renders"

SCENES = [
    ("Sha256Avalanche", "sha256_avalanche.gif"),
    ("DiffieHellmanScene", "diffie_hellman.gif"),
    ("MerkleProofScene", "merkle_proof.gif"),
]


def find_mp4(scene_name: str) -> Path:
    matches = sorted(MEDIA_DIR.rglob(f"{scene_name}.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not matches:
        raise FileNotFoundError(f"No MP4 found for {scene_name} under {MEDIA_DIR}")
    return matches[0]


def mp4_to_gif(mp4: Path, gif: Path, width: int = 720, fps: int = 12) -> None:
    palette = OUT_DIR / f"{gif.stem}_palette.png"
    vf_base = f"fps={fps},scale={width}:-1:flags=lanczos"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mp4), "-vf", f"{vf_base},palettegen", str(palette)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(mp4), "-i", str(palette),
            "-lavfi", f"{vf_base} [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=3",
            str(gif),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    palette.unlink(missing_ok=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for scene, gif_name in SCENES:
        mp4 = find_mp4(scene)
        gif = OUT_DIR / gif_name
        mp4_to_gif(mp4, gif)
        size_kb = gif.stat().st_size / 1024
        print(f"Rendered {gif.name:<24} ({size_kb:6.1f} KB) from {mp4}")


if __name__ == "__main__":
    main()
