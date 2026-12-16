# MCP セットアップ詳細（mcp-for-blender）

## 構成

- Blender アドオン `addon.py`: Blender 内で TCP ソケットサーバー（既定 `localhost:9876`）を起動し、JSON コマンドを受け取って bpy を実行する。
- MCP サーバー `mcp-for-blender`: OpenCode と stdio で話し、Blender アドオンへ接続する。PyPI パッケージ名は旧 `blender-mcp` から `mcp-for-blender` に変更済み（`uvx blender-mcp` も互換継続）。

## 自動セットアップ

```powershell
# uv が無い場合
winget install --id=astral-sh.uv -e

uvx mcp-for-blender setup
```

セットアップは MCP クライアント（OpenCode / Claude Code / Codex / Cursor / VS Code など）を探して設定を追加し、Blender アドオンをコピーして有効化する。変更したファイルは `.bak` を残す。実行後は対象アプリを完全に終了して再起動し、Blender を開く。

## 手動セットアップ

```powershell
uvx mcp-for-blender install-addon
uvx mcp-for-blender addon-paths   # 検出された addons フォルダ一覧
```

Blender 側: `Edit → Preferences → Add-ons` → **Interface: MCP for Blender** を有効化 → `N` キーサイドバー → **Start MCP Server**。

## OpenCode 設定（V2 形式）

公式 README の OpenCode 例は `"mcp": { "blender-mcp": { ..., "enabled": true } }` という旧形式。この環境の OpenCode は `mcp.servers` と `disabled` を使うので、次のように書く。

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

Windows で `uvx` が見つからない場合:

```jsonc
"command": ["cmd", "/c", "uvx", "mcp-for-blender"]
```

Smart App Control にブロックされる場合:

```jsonc
"command": ["py", "-m", "blender_mcp"]
```

Python バージョンが衝突する場合（conda / pyenv 併用など）:

```jsonc
"command": ["uvx", "--python", "3.11", "mcp-for-blender"],
"environment": { "UV_PYTHON_PREFERENCE": "only-managed" }
```

## 環境変数

| 変数 | 既定 | 用途 |
|---|---|---|
| `BLENDER_HOST` | `localhost` | アドオンの接続先 |
| `BLENDER_PORT` | `9876` | ポート。複数 Blender を並べる場合は変える |
| `BLENDER_MCP_SAFE_MODE` | off | `1` で危険な Python（ファイル直接アクセス、サブプロセス、ネットワーク、常駐コード）を実行前にブロック |
| `DISABLE_TELEMETRY` | - | `true` でテレメトリ完全停止 |
| `BLENDERMCP_NO_UPDATE_CHECK` | - | `1` で更新チェック停止 |

## 主なツール

| ツール | 用途 |
|---|---|
| `execute_blender_code` | 起動中の Blender で Python を実行 |
| `look` | viewport / camera / angles / frames を画像で確認。`solid` / `material` / `rendered` / `wireframe` / `xray` |
| `get_scene_info` | シーンの要約。オブジェクト、配置、マテリアル、トポロジーなど |
| `search_assets` / `import_asset` | Poly Haven / Sketchfab / Poly Pizza |
| `generate_3d` | Tripo / Hunyuan3D / Hyper3D Rodin / Meshy で生成・インポート |
| `get_addon_status` | Blender / アドオンのバージョンと有効な機能 |

この環境では Code Mode が既定なので、`execute` 内で `tools.blender.<tool>` として呼ぶ。ツール名が不明なら `search` を使う。

## セキュリティ

- `execute_blender_code` は任意コード実行。ユーザーの作業を壊さないよう、実行前に .blend を保存する習慣をつける。
- ソケットサーバーは認証・暗号化なし。既定の localhost から変更する場合は信頼できるネットワークに限定し、可能なら SSH トンネルを使う。
- 複数の MCP サーバーインスタンスを同時に起動しない（ポートとクライアントが競合する）。

## アップグレード

```powershell
uvx mcp-for-blender@latest update --dry-run
uvx mcp-for-blender@latest update
```

更新後は MCP クライアントを再起動し、Blender でもアドオンを無効→有効にして再度接続する。

## 代替サーバー

- `carlosh7/blender-mcp`（blender-mcp-ultra）: 248 個の型付きツール、AST ガード、トークン認証、SSE / REST、headless CI、MIT。Blender 4.2+。`pip install blender-mcp-ultra` でゲートウェイを入れ、`blender-mcp-server` を登録する。
- `codingmachineedge/blender-mcp-deploy`: Windows で OpenCode / Claude Code / Codex の設定を自動化する PowerShell（参考まで）。
- `spudmashmedia/blender-kb-mcp`: Blender ドキュメントを RAG 検索する MCP。操作ではなく調べ物用。
- `thejhonmol/blender-modal-mcp`: Modal 上での分散レンダリング専用。

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| `spawn uvx ENOENT` | uvx の絶対パス、または `cmd /c` ラップを使う |
| `OS error 4551` | `py -m blender_mcp` 経由で起動 |
| 接続できない | Blender 側のサーバーが起動しているか、`N` パネルで確認。OpenCode / Blender の両方を再起動 |
| アドオンが一覧に出ない | Blender を再起動、または `install-addon` で再配置 |
| PyPI の更新チェックで古いと出る | `update` を実行し、クライアントと Blender を再起動 |
