# bpy レシピ集

Blender 5.3.1 で動作確認済みの API を中心にした定型。API の詳細は必要に応じて Context7 の `/websites/blender_api` で確認する。

## 起動と引数

```powershell
& '<Steam のインストール先>\steamapps\common\Blender\blender.exe' --background --python script.py -- arg1 arg2
```

```python
import sys
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
```

既存 .blend を開く場合は exe の直後にファイルを置く:

```powershell
& '...\blender.exe' 'C:\scenes\scene.blend' --background --python script.py
```

## シーンの初期化

新規シーンを作るときだけ。既存シーンを触るときは絶対に実行しない。

```python
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
```

既存シーンのオブジェクトを消す場合（指示があるときのみ）:

```python
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
```

## オブジェクト

```python
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
cube = bpy.context.object
cube.name = "Cube"
cube.scale = (1, 1, 2)

bpy.ops.mesh.primitive_uv_sphere_add(location=(3, 0, 1), radius=0.5)
sphere = bpy.context.object
```

## マテリアル（Principled BSDF）

```python
mat = bpy.data.materials.new("Wood")
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.45, 0.25, 0.1, 1.0)
bsdf.inputs["Metallic"].default_value = 0.0
bsdf.inputs["Roughness"].default_value = 0.55
cube.data.materials.append(mat)
```

Blender 5.3 では新規マテリアルに最初からノードツリーと Principled BSDF があるため、`mat.use_nodes = True` は不要（非推奨、6.0 で削除予定）。古い 4.x のコードを移植するときだけ追加する。

## カメラ

```python
from mathutils import Vector

bpy.ops.object.camera_add(location=(6, -7, 5))
cam = bpy.context.object
target = Vector((0, 0, 1))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
scene.camera = cam
```

## ライト

```python
bpy.ops.object.light_add(type="AREA", location=(2, -3, 6))
light = bpy.context.object
light.data.energy = 1000
light.data.shape = "DISK"
light.data.size = 5
light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
```

## レンダー

```python
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = r"C:\out\preview.png"
bpy.ops.render.render(write_still=True)
```

EEVEE を使う場合は `scene.render.engine` に利用可能な identifier を設定する。バージョンで identifier が変わりうるので、固定値を決め打ちする前に `scene.render.bl_rna.properties["engine"].enum_items` で確認する。

## 保存

```python
bpy.ops.wm.save_mainfile(filepath=r"C:\out\result.blend", compress=True)
```

上書きを避けたい場合は `bpy.ops.wm.save_as_mainfile(filepath=..., incremental=True)` を使う（利用可能なオプションは `bl_rna` で確認）。

## 書き出し

```python
bpy.ops.export_scene.gltf(filepath=r"C:\out\model.glb", export_format="GLB")
bpy.ops.wm.obj_export(filepath=r"C:\out\model.obj")
```

### Unity 向け FBX（単位スケールの罠）

```python
bpy.ops.export_scene.fbx(
    filepath=r"C:\out\model.fbx",
    use_selection=True,
    object_types={'ARMATURE', 'MESH'},
    add_leaf_bones=False,
    bake_anim=False,
    apply_unit_scale=True,                # 既定
    apply_scale_options='FBX_SCALE_ALL',  # 既定
    global_scale=1.0,
)
```

`apply_scale_options='FBX_SCALE_NONE'`（単位変換なし）で書き出すと、アーマチュアやメッシュの
オブジェクト自体に 100 倍スケールが焼き込まれる。Unity に取り込むと階層の lossyScale が 100 になり、
VRCPhysBone の半径 1cm が実効 1m として描画・動作する（蜘蛛の巣状の巨大なギズモ球が出る）。
Unity 側のインポート設定（Convert Units / Scale Factor / Use File Scale）を総当たりしても消せないので、
必ず書き出し側で直す。取り込み後に Armature の lossyScale が 1 前後であることを確認する。

## アニメーション

```python
obj.location = (0, 0, 0)
obj.keyframe_insert(data_path="location", frame=1)
obj.location = (3, 0, 0)
obj.keyframe_insert(data_path="location", frame=60)

scene.frame_start = 1
scene.frame_end = 60
scene.render.filepath = r"C:\out\frames\frame_"
bpy.ops.render.render(animation=True)
```

## シーン情報の取得

```python
print("objects:", [(o.name, o.type, tuple(round(v, 2) for v in o.location)) for o in scene.objects])
print("engine:", scene.render.engine)
```

## 確認のコツ

- ヘッドレスで作った結果は、可能なら画像を開いて目視する（数値だけでは配置ミスに気づけない）。
- MCP が使えるなら `look` で複数角度から見る。
- 失敗したら原因を 1 つに絞り、小さなスクリプトで再現してから直す。
