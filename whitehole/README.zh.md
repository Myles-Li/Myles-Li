# 白洞

[打开交互版](https://myles-li.github.io/Myles-Li/?lang=zh) · [看着色器源码](../docs/field.glsl) · [English](README.md)

主页上看到的是一段预先画好的循环动画。打开交互版，点 **开始实时渲染** 才会启动 WebGL。拖动可以改变视角，滚轮可以拉近拉远。

默认会在播放时自动调整分辨率，暂停后再显示高清画面。打开 **持续高清**，光环转动、拖动视角和缩放时都会保持暂停时的分辨率。设备性能有限时，帧率可能降低。再点一次就能切回自动画质。

## 一圈圈的光从哪来

想象同一片星空被反复映进洞口。越靠近外缘，每一层能占的地方就越窄。试着调节层数，看看同一段亮弧在不同的环里出现了几次。

这是对旋转白洞的艺术想象。着色器从屏幕上每个像素的位置出发，算出它对应的星空和盘面颜色。这里没有求解 Kerr 时空的测地线方程。

## 实现与参考

[交互程序](../docs/viewer.js)和[动画渲染脚本](render.py)共用同一份[着色器](../docs/field.glsl)。我用 Codex 辅助开发。下面的参考资料提供了视觉和光路方面的思路，项目没有采用其中的着色器代码、贴图或视频帧。

- [实时 Kerr 白洞视频](https://www.bilibili.com/video/BV1oVRHBsExz/)启发了层层光环的设计，以及盘面随视角变化的效果。
- 阅读 [NPGS 的着色器](https://github.com/baopinshui/NPGS/blob/HEAD/NPGS/Sources/Engine/Shaders/BlackHole_common.glsl)时，参考了让光路穿过视界后继续延伸的思路。
- [Shadertoy 上的 Kerr Newman Black Hole](https://www.shadertoy.com/view/wXdfzj)是最初的视觉参考，未采用其源码。

## 天秤座

我是天秤座，就把 GitHub 上的置顶项目放到了星座里。点开[完整星图](https://myles-li.github.io/Myles-Li/atlas.html?lang=zh)，每一颗星都可以选。五角星旁的数字是公开项目收到的 GitHub 星标总数，光柱记录最近八周每天的贡献次数。

[自动更新](https://github.com/Myles-Li/Myles-Li/actions/workflows/observatory.yml)设为每 5 分钟检查一次公开项目和置顶顺序。个人账号、[AI](https://github.com/Myles-AI-Research)、[数学](https://github.com/Myles-Math-Research)和[物理](https://github.com/Myles-Physics-Research)组织的项目增减，或置顶发生变化时，星图会重新生成。星标和贡献统计每小时刷新。任务排队和图片缓存可能让新图晚些显示。

左下方的蓝色星球由程序生成。地平线、云层和夜面的灯光都是想象中的景色。想看生成方法，可以打开[宽屏版](../art/sky.cjs)、[手机版](../art/horizon.cjs)和[星图脚本](../art/observatory.py)。星位来源、字体许可和复现步骤见[英文说明](README.md#libra)。
