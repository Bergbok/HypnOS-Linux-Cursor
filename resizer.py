#!/usr/bin/env python3
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
SIZE = 32
SCALES = 1, 2, 3, 4

THEMES = {
    'HypnOS': 'assets',
    'HypnOS-Dark': 'assets/dark',
}


def build(config, assets, output):
    lines = []
    with TemporaryDirectory() as tmp:
        for scale in SCALES:
            for line in config.read_text().splitlines():
                # progress is 36px but has to be labelled 32 to match the rest
                _, x, y, path, *delay = line.split()
                name = Path(path).name
                source = assets / name
                if not source.exists():
                    source = SRC / path

                image = Image.open(source).convert('RGBA')
                image = image.resize(
                    (image.width * scale, image.height * scale),
                    Image.Resampling.NEAREST,
                )
                image.save(f'{tmp}/{scale}-{name}')
                lines.append(
                    ' '.join(
                        [
                            str(SIZE * scale),
                            str(int(x) * scale),
                            str(int(y) * scale),
                            f'{scale}-{name}',
                            *delay,
                        ]
                    )
                )

        subprocess.run(
            ['xcursorgen', '-p', tmp, '-', output],
            input='\n'.join(lines) + '\n',
            text=True,
            check=True,
        )


for theme, assets in THEMES.items():
    output = ROOT / 'cursor' / theme / 'cursors'
    output.mkdir(parents=True, exist_ok=True)

    for config in SRC.glob('*.cursor'):
        if config.stem != 'progress':  # static version of progress-anim
            build(config, SRC / assets, output / config.stem.removesuffix('-anim'))

    print(f'Built {theme}')
