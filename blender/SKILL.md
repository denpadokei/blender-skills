---
name: blender
description: OpenCode から Blender を操作して 3D モデリング、シーン構築、マテリアル、ライティング、アニメーション、レンダリング、.blend の保存・編集を行う。「Blender で～して」「3D モデルを作って」「レンダーして」「bpy スクリプトを書いて」「MCP で Blender を操作して」「Steam 版 Blender」などと言われたら、明示的にスキル名が出ていなくても必ずこのスキルを使う。mcp-for-blender の導入・設定とツール、ヘッドレス bpy 実行、Steam 版 Blender 5.3.1 のパス、目視確認のループを扱う。Unity / Godot の 3D の話は対象外。
---

# Blender 操作スキル

## まず経路を決める

| やりたいこと | 経路 |
|---|---|
| 今開いているシーンを触る、見た目を見ながら直す | MCP（対話操作） |
| 新規シーンを一括生成、レンダーだけ、CI で回す | ヘッドレス CLI |
| 作ってから最終レンダーまで一気に | MCP で作成・保存 → ヘッドレスで描画 |

判断に迷ったら MCP を選ぶ。ただし MCP のセットアップがまだなら、まずユーザーに確認してから導入する（後述）。

## このマシンの環境（2026-12-16 に確認済み）

- Blender 実行ファイル: Steam 版なら `<Steam のインストール先>\steamapps\common\Blender\blender.exe`
- バージョン: **Blender 5.3.1**（Steam 版）。Steam の更新で変わるので、重要な作業前には `& '<上記パス>' --version` で確認する。
- ユーザー設定ディレクトリ: `%APPDATA%\Blender Foundation\Blender\5.3\`
- `uv` / `uvx`: `%LOCALAPPDATA%\Microsoft\WinGet\Links\`
- OpenCode 設定ファイル: `%USERPROFILE%\.config\opencode\opencode.jsonc`
  - MCP は V2 形式（`mcp.servers` 配下、無効化は `enabled` ではなく `disabled`）。古い README の例をそのまま貼らない。

## 対話操作（MCP: mcp-for-blender）

### セットアップが未完了の場合

1. `uvx mcp-for-blender setup` が OpenCode を含むクライアント設定と Blender アドオン導入を自動で行う。ただし **既存の設定ファイルを書き換える** ので、先に `opencode.jsonc` を読んで差分を確認し、ユーザーに説明してから実行する。勝手に実行しない。
2. 手動で入れる場合:
   - `uvx mcp-for-blender install-addon`
   - Blender で `Edit → Preferences → Add-ons` → **Interface: MCP for Blender** を有効化
   - 3D ビューで `N` キー → MCP for Blender タブ → **Start MCP Server**

OpenCode 側の設定（V2 形式）:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "blender": {
        "type": "local",
        "command": ["uvx", "mcp-for-blender"],
        "environment": {
          "BLENDER_HOST": "localhost",
          "BLENDER_PORT": "9876"
        },
        "timeout": { "startup": 120000 }
      }
    }
  }
}
```

この環境は Code Mode が有効なので、MCP ツールは `execute` 内の `tools.blender.<tool>(...)` として呼ぶ。正確な名前は `search` で引く。接続されていない場合は `/mcps` で確認するよう案内し、設定を黙って上書きしない。

### 作業の型

1. `get_scene_info` で現在のシーンを把握する。ユーザーの .blend を勝手に消さないため。
2. `execute_blender_code` で bpy を実行する。一度のコードは小さく保ち、失敗したら差分を絞って再試行。
3. `look` でレンダー / ビューポートを実際に見る。数値やログだけを信じず、必ず目視で確認する。
4. 満足したら .blend を保存する。既存ファイルを上書きする場合は事前にもらった指示を確認し、必要なら別名で保存する。

### 注意点

- `execute_blender_code` は任意の Python を実行する。作業前に保存を促し、`BLENDER_MCP_SAFE_MODE=1` を推奨する。
- ソケット（既定 9876）は認証なし。localhost のまま使い、リモート公開は信頼できるネットワークだけで行う。
- 複数の Blender バージョンが入っている環境では、アドオンを有効にした Blender と MCP が接続する先が一致しているかを確認する。

## ヘッドレス実行（MCP 不要）

ヘルパーを使う（Steam の exe を解決して `--background --python` で起動し、`--` 以降を bpy スクリプトへ渡す）:

```powershell
python %USERPROFILE%\.config\opencode\skills\blender\scripts\blender_cli.py path\to\script.py --arg1 value
python ...\blender_cli.py --blend path\to\scene.blend path\to\script.py
```

直接実行する場合:

```powershell
& '<Steam のインストール先>\steamapps\common\Blender\blender.exe' --background 'C:\path\scene.blend' --python 'C:\path\script.py' -- arg1 arg2
```

- 既存 .blend を開くなら **exe の直後** に .blend を置く。順番を間違えると開かれない。
- bpy 側では `sys.argv` の `--` より後ろが自前引数。
- 出力先は絶対パスにする。作業ディレクトリ依存の相対パスは避ける。
- 長いレンダーでは shell のタイムアウトを明示する。

## bpy の基本形

新規シーンを作る最小例。既存シーンを消す処理は「新規作成」のときだけ使う。

```python
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
obj = bpy.context.object
obj.name = "Cube"

mat = bpy.data.materials.new("RedMetal")
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.8, 0.1, 0.1, 1.0)
bsdf.inputs["Metallic"].default_value = 0.6
bsdf.inputs["Roughness"].default_value = 0.3
obj.data.materials.append(mat)

bpy.ops.object.camera_add(location=(5, -6, 4))
cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

bpy.ops.object.light_add(type="AREA", location=(2, -3, 5))
light = bpy.context.object
light.data.energy = 1000
light.data.shape = "DISK"
light.data.size = 5

scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = r"C:\path\to\preview.png"
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_mainfile(filepath=r"C:\path\to\output.blend")
```

その他の定型は `references/bpy-recipes.md` を参照。

## よくある失敗

- `spawn uvx ENOENT`: GUI 起動の OpenCode が PATH を継承していない。`command` を `["cmd", "/c", "uvx", "mcp-for-blender"]` にするか、uvx の絶対パスを指定。
- OS error 4551（Smart App Control）: 署名なしランチャーがブロックされる。`["py", "-m", "blender_mcp"]` を使う。
- レンダーが真っ黒: カメラの向き、ライトの位置・出力、被写体の位置を `look` で確認する。
- アドオンが見つからない: バージョンフォルダ（5.0 / 5.1 / 5.3）と有効化した Blender が食い違っている。5.3.1 用に再導入する。
- Unity 向け FBX の階層が 100 倍になる: `FBX_SCALE_NONE` で書き出すとオブジェクトに ×100 が焼き込まれる（PhysBone のギズモと半径が 100 倍に）。既定の `FBX_SCALE_ALL` で書き出す。詳細は `references/bpy-recipes.md`。
- パスに空白がある: 必ずクォートで囲む。

## 参照ファイル

- `references/mcp-setup.md`: MCP の詳細設定、環境変数、代替サーバー、セキュリティ
- `references/bpy-recipes.md`: 色々な bpy レシピ
- `scripts/blender_cli.py`: ヘッドレス実行ヘルパー
