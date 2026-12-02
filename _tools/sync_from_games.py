"""ゲームのフォルダから、サイトにアプリの画像を持ってくる道具

使い方(このフォルダで): python _tools/sync_from_games.py
  - _data/apps.yml の各アプリの source を読み、ゲームのフォルダ(E:\\ゲーム開発\\<folder>)から
    アイコン → assets/apps/<id>/icon.png
    スクリーンショット(フォルダの中の画像を名前の順に)→ assets/apps/<id>/screenshot-1.png, -2.png …
    をコピーする。枚数が apps.yml の screenshots と違うときは知らせる
  - ストアの説明文とプライバシーポリシーの原本が、前に写したときから変わっていたら知らせる
    (サイト版の description と privacy/<id>.md を直す必要がある。直したら --mark-synced で記録する)

  python _tools/sync_from_games.py --mark-synced   … 今の原本を「写し終えた」と記録する

ゲームのフォルダは読むだけ。書き込まない。署名鍵などの秘密のファイルは読まない。
必要なのは Pillow(画像の大きさを確かめるため)と pyyaml。
"""
import hashlib
import json
import os
import shutil
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMES = os.path.abspath(os.path.join(ROOT, "..", ".."))  # E:\ゲーム開発
STATE = os.path.join(ROOT, "_tools", "sync_state.json")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def main(mark):
    apps = yaml.safe_load(open(os.path.join(ROOT, "_data", "apps.yml"), encoding="utf-8"))
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    ok = True
    for app in apps:
        src = app.get("source")
        if not src:
            continue
        game = os.path.join(GAMES, src["folder"])
        dest = os.path.join(ROOT, "assets", "apps", app["id"])
        os.makedirs(dest, exist_ok=True)
        print(f"■ {app['name']}({src['folder']})")

        # アイコン
        if src.get("icon"):
            shutil.copyfile(os.path.join(game, src["icon"]), os.path.join(dest, "icon.png"))
            print("  アイコンをコピーした")

        # スクリーンショット
        if src.get("screenshots"):
            sdir = os.path.join(game, src["screenshots"])
            shots = sorted(n for n in os.listdir(sdir) if n.lower().endswith(IMAGE_EXT))
            for i, name in enumerate(shots, 1):
                ext = os.path.splitext(name)[1].lower()
                shutil.copyfile(os.path.join(sdir, name), os.path.join(dest, f"screenshot-{i}{ext}"))
            print(f"  スクリーンショットを {len(shots)} 枚コピーした")
            if len(shots) != len(app.get("screenshots") or []):
                ok = False
                print(f"  [要確認] apps.yml の screenshots は {len(app.get('screenshots') or [])} 枚。{len(shots)} 枚に合わせて直す")

        # 原本の変更の確認
        for key, label in (("store_text", "ストアの説明文"), ("privacy_policy", "プライバシーポリシーの原本(日本語)"),
                           ("privacy_policy_en", "プライバシーポリシーの原本(英語)")):
            if not src.get(key):
                continue
            h = digest(os.path.join(game, src[key]))
            k = f"{app['id']}:{key}"
            if mark:
                state[k] = h
            elif state.get(k) != h:
                ok = False
                print(f"  [要確認] {label}({src[key]})が、前に写したときから変わっている → サイト版を直してから --mark-synced")
    if mark:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        print("今の原本を「写し終えた」と記録した")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main("--mark-synced" in sys.argv) else 1)
