"""Read-only preflight for a fresh Antigravity conversation. Never creates a project."""
from pathlib import Path
import shutil
import sys

from feimao_review import REFS
from vo_batch import PROFILES

ROUTE = 'feimao-3d'
SKILL = '半只肥猫3D视频/SKILL.md'
ENTRY = '00-feimao-video.md'
REQUIRED = (
    'docs/FEIMAO-SIX.md', 'templates/visual-plan.example.json',
    'scripts/scaffold_video.py', 'scripts/feimao_review.py', 'scripts/verify_ship.py',
    'scripts/shot_motion.py', 'scripts/visual_check.py', 'scripts/vo_batch.py',
    'engines/black-studio-cinema.js', 'engines/cinema-webgl.js', 'engines/cinema-v8.js',
    'engines/core.js', 'assets/vendor/gsap.min.js', 'assets/bgm/05-industrial-cinematic.mp3',
    'brands/feimao/emblem_b_wafer_master.jpg', 'brands/feimao/outro_sfx.wav',
)


def check(config, movies):
    """Check current paths, not the cwd or placeholders in the example project."""
    root = config / 'skills'
    core = root / '_video-core'
    failures = []
    for rel in REQUIRED:
        path = core / rel
        if not path.is_file() or not path.stat().st_size:
            failures.append('缺少 ' + str(path))
    for file, markers in (
        (config / 'rules' / ENTRY, ('trigger: always_on', SKILL, ROUTE, 'feimao_start.py')),
        (root / SKILL, ('FEIMAO-SIX.md', 'feimao_start.py', '--design', '--pilots', '--release', '--mock')),
        (core / 'docs/FEIMAO-SIX.md', ('first-plate.json', 'gateA.approved', *REFS)),
        (root / '产业拆解视频/scripts/qc.py', ('feimao',)),
    ):
        if not file.is_file() or not all(key in file.read_text(encoding='utf-8') for key in markers):
            failures.append('入口缺失或版本不一致 ' + str(file))
    voice = PROFILES[ROUTE]
    if (voice['speaker'], voice['model'], voice['rate'], voice['cover_dur']) != (
        'multi_male_liufei2_v3_uranus_bigtts', 'doubao-seed-tts-3.0', 0, .50
    ):
        failures.append('横版预设音色、模型、语速或封面时长异常')
    for cmd in ('ffmpeg', 'ffprobe', 'hyperframes'):
        if not shutil.which(cmd):
            failures.append('当前 PATH 找不到 ' + cmd)
    for code,(pattern,_) in REFS.items():
        matches = list(movies.glob(pattern))
        if len(matches) != 1 or not matches[0].is_file() or not matches[0].stat().st_size:
            failures.append(f'{code} 缺少唯一可读母版 {movies / pattern}')
    return failures


def main():
    home = Path.home()
    issues = check(home / '.gemini/config', home / 'Movies/半只肥猫/成品汇总')
    if issues:
        sys.exit('当前步骤缺少条件，保留原工程。\n'+'\n'.join(issues))
    print('半只肥猫 · feimao-3d · 1920×1080 30 fps · black-studio-cinema')
    print('新片含首尾不超过 5 分钟（300 秒），讲完整就结束，不设最低时长。')
    print('六期母版路径齐全。刘飞 3.0 原速，沿用原声，新增付费须有授权。')
    print('另核 Gemini Neon / High。实物查证 → --design → 无字原图独立审片 → 3 秒真动作 → 三支样片 --pilots → 全部分幕 → --release。')
    print('仅完成本地预检，未生成、未调用配音，未签收。')


if __name__ == '__main__':
    main()
