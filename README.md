# 亲子安全对照图

一个为 3–6 岁孩子制作无字安全漫画的英文 Skill。家长可以用中文描述场景。信息不足时，助手会分轮帮助家长选定想教的动作，再确定分镜。左列画危险动作和可能的直接影响，右列画孩子能照着做的安全动作和自然结局。

## 怎么用

1. 在会话中加载 [英文 Skill](child-safety-comic/SKILL.md)，描述场景。例如说「我家孩子滑滑梯有点危险」。助手会先让你在「等出口空了再滑」「坐稳、脚朝前」「滑到底后离开出口」等教学目标中选一个。
2. 确定目标后，选故事画到哪里，例如「画到两人碰一下」或「继续画到大人过来」。助手会从两边的结局倒推过程，再给出格数和分镜供确认。
3. 确认后默认一次生成一张整页漫画。外部工具可直接复制整页英文提示词。先核对两列和约定行数，再沿实际格线裁成各格，以 `r1-left.png`、`r1-right.png` 等文件名保存并验收。指定只生成一次时，记录失败格后停止；允许补画时，只修影响阅读的格子。也可以明确要求逐格生成。
4. 在仓库根目录，用 Python 3 和 Pillow 9.1+ 对单格建立验收记录，再生成预览。将下列命令中的 `panels` 换成图片目录，行数按已确认的分镜选择 2、3 或 4，输出使用新文件名。

```sh
python child-safety-comic/scripts/assemble.py panels --rows 3 --start-review review.json
python child-safety-comic/scripts/assemble.py panels --rows 3 --output preview.png
```

助手在记录中填写每格的分镜条件（`condition`）、实际看见的证据（`evidence`）和结果（`status`）。仅通过的格子标为 `passed`。换图后重新建立记录并复查相邻格。验收预览时缩至约 360 像素宽，分别遮住一列，把实际读出的动作和结局填入 `columns` 对应一侧。两列都通过后，将预览命令打印的哈希填入 `preview_sha256`，再正式导出。

```sh
python child-safety-comic/scripts/assemble.py panels --rows 3 --review review.json --output comic.png
```

想在另一款能对话的生图工具里从头选择，可以先粘贴 [英文交互提示词](child-safety-comic/references/interactive-prompt.txt)，再描述场景。只接收生图指令的工具可直接使用选定后的英文画稿提示词。

## 单张整页实测

[够高处的书（六格）](examples/single-page/book.png)和[路沿追球（八格）](examples/single-page/curb.png)各用一次生图调用。前者通过凳子倾斜和递书动作呈现两种结果；后者在手机宽度仍能看出孩子是否越过路沿，车身与手臂的具体接触较难辨认。楼梯样例则出现了动作相近的相邻格。整页模式仍需单列阅读和关键动作验收。

## 楼梯漫画实测记录

一次 6-luna 独立生图测试使用了完整的六格分镜。首版出现了三类问题，子 Agent 最初仍认为画面符合分镜。

- **动作不够明确。** 危险格的前脚悬在下一级踏面上方，像在正常下楼。重画后能看出双脚离开踏面，但仍难以辨认哪只脚错过了哪一级。验收现在需要同时指出目标踏面、鞋底的位置和失去支撑的姿势。
- **连续性有偏差。** 首版楼梯从木色变成灰蓝色，左列末格的下楼方向反转。重画修正了方向和主要配色，但首行左右的扶手结构和衣服口袋仍不同。支持参考图时，两列共用同一张起始参考图，验收时对照实际画面检查这些细节。
- **验收判断过宽。** 修订版的睁眼处仍有难以分辨的虹膜和瞳孔。子 Agent 将六格全部标为通过，拼图脚本随即导出。现在逐格检查明确要求排除容易误读的动作，并在全尺寸查看眼睛和其他画面细节。脚本核对记录与图片版本，视觉证据由助手检查。

测试中 Windows 默认 Python 启动器不可用，改用有 Pillow 的 Codex 内置 Python 完成了组装。

## 漫画示例

可以按事情发生的地方找例子，也可以按想讲清的动作找分镜。

| 按生活场景 | 按分镜重点 |
| --- | --- |
| [居家生活](examples/by-setting/home/) | [碰到危险物](examples/by-action/hazardous-contact/) |
| [出门与交通](examples/by-setting/traffic/) | [身体失去支撑](examples/by-action/loss-of-support/) |
| [游乐与运动](examples/by-setting/play-and-sports/) | [进入移动路线](examples/by-action/crossing-paths/) |
| [公共场所与集体活动](examples/by-setting/public-and-group/) | [主动开口求助](examples/by-action/asking-for-help/) |
| [户外、自然与动物](examples/by-setting/outdoors-and-animals/) |  |

### 够高处的书

孩子可以把想要的书指给大人看，站在地面等大人递过来。

<img src="examples/by-setting/home/wordless-book.png" alt="左列孩子踩凳取书摔坐，右列孩子站在地上请大人取书并接到书" width="440">

### 关门夹手

中间一行放大门边，画出手指伸进门缝和双手收在胸前的区别。

<img src="examples/door-pinches-fingers.png" alt="无字六格漫画，左列手伸进门缝后被夹，右列退开并收好双手" width="440">

### 下楼扶扶手

左列画出下楼、踩空和脸颊触地，右列画出握稳扶手、逐步走到平地。

<img src="examples/wordless-stairs.png" alt="左列双手插兜下楼后踩空、脸颊触地，右列握住扶手稳稳下楼" width="440">

### 路边追球

用路沿标出该停的位置，再用车头和驶离的车尾交代车辆方向。

<img src="examples/by-setting/traffic/wordless-curb.png" alt="左列追球进入车道，被车碰倒后抱腿哭，右列牵着大人的手留在人行道，车辆向右驶离" width="440">

## 出图标准

- 默认两列三行，每列都有起始、过程和结果。碰撞与事后反应需要分开看时，加到四行。明确要求四格时，可以选精简剧情。
- 图中只画人物、动作、相关物体和必要环境。家长来讲述。睁开的眼睛画出清晰的眼白、深色虹膜和较小的瞳孔。
- 用接触、失衡、缩手等动作画清直接影响，按场景决定是否出现眼泪。画面保持无血腥、无伤口。
- 交付前检查左右的因果顺序、人物与物体的位置连续性，以及每个人的手臂、手指和抓握动作。
