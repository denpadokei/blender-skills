# blender-skills

OpenCode のエージェントスキル集（Blender 系）。MIT ライセンス。

## 含まれるスキル

### `blender`

OpenCode から Blender を操作して 3D モデリング、シーン構築、マテリアル、ライティング、アニメーション、レンダリング、`.blend` の保存・編集を行うスキル。

- **MCP（mcp-for-blender）** 経由の対話操作と、**ヘッドレス CLI**（`blender --background --python`）の両方を扱う
- このマシンでの導入手順、MCP サーバー設定、セキュリティ上の注意を含む
- bpy の定型レシピ（`references/bpy-recipes.md`）と、Unity 向け FBX 書き出しの単位スケールの罠などのメモを収録
- ヘッドレス実行ヘルパー `scripts/blender_cli.py` 付き

## インストール

`blender` フォルダを OpenCode のスキルディレクトリへコピーする:

```powershell
Copy-Item -Recurse blender "$env:USERPROFILE\.config\opencode\skills\"
```

MCP 連携を使う場合は [mcp-for-blender](https://pypi.org/project/mcp-for-blender/) のセットアップと Blender アドオンの有効化が必要（詳細は `blender/references/mcp-setup.md`）。

## 動作環境

- Blender 5.3.1 で確認（Steam 版）
- `uv` / `uvx`（MCP サーバー起動用）

## ライセンス

MIT License（[LICENSE](LICENSE) 参照）。
