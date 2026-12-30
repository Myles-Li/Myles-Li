# White Hole

[Open the live view](https://myles-li.github.io/Myles-Li/) · [Read the fragment shader](../docs/field.glsl) · [See the profile](https://github.com/Myles-Li) · [中文](README.zh.md)

The view is an artistic interpretation of a rotating white hole. It uses a procedural star field, a bent luminous disk and repeated images of the sky. The inner rings get closer together toward their outer edge. The slider changes how many images fit into that space. This visual approximation makes no claim to solve the Kerr geodesic equations.

## Implementation and references

The [interactive viewer](../docs/viewer.js) and [animation renderer](render.py) share a [fragment shader](../docs/field.glsl). I used Codex to help build them. The references below informed the design. The project uses no shader code, textures or video frames from those sources.

* [Baopinsui’s real-time Kerr white hole video](https://www.bilibili.com/video/BV1oVRHBsExz/) inspired the layered rings and the changing appearance of the disk.
* The [NPGS shader](https://github.com/baopinshui/NPGS/blob/HEAD/NPGS/Sources/Engine/Shaders/BlackHole_common.glsl) was consulted for the idea of continuing light paths across horizons. This project generates an image directly from screen coordinates.
* [Kerr Newman Black Hole on Shadertoy](https://www.shadertoy.com/view/wXdfzj) was the initial reference suggested for the project. Its source was not used.

## Running it

From the repository root, serve the viewer with `python -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [localhost](http://127.0.0.1:8000/). Press **Start live view** to initialize WebGL 2. Drag to change the viewing angle. Use the wheel or the zoom slider to move closer.

By default, the viewer adjusts resolution during playback and sharpens the image when paused. Switch on **Live HD** to keep the paused resolution while the rings move, even as you drag or zoom. Slower devices may show fewer frames per second. Press **Live HD** again to return to automatic quality.

**Random project** draws from the [public project index](https://github.com/Myles-Li/Myles-Li/tree/orbits) without repeating a project until the list runs out.

The profile banner is pre-rendered at 1680 × 588. Its 68 frames loop every 6.392 seconds on desktop and mobile. The loop flag is the only byte that changed from the two-play version. Browsers that request reduced motion get a still instead. No WebGL runs on the GitHub profile. On Windows, with Python, Pillow, ModernGL, OpenGL 3.3 and Segoe UI Light installed, run `python whitehole/render.py 68` from the repository root to regenerate both WebP images and the viewer cover. The font file is read locally. It is not distributed.

## Libra

[Open the project atlas](https://myles-li.github.io/Myles-Li/atlas.html) · [Browse the index](https://github.com/Myles-Li/Myles-Li/tree/orbits)

I'm a Libra. I use six bright stars in the constellation for my pinned projects. Their positions use rounded [J2000 coordinates](https://en.wikipedia.org/wiki/List_of_stars_in_Libra) projected onto a plane with north up and east left. The [IAU teaching chart](https://www.astro4edu.org/resources/diagram/9P17by35Gr8/) gives the sky orientation. The wide cover stretches the horizontal projection slightly to separate the stars. The connecting lines, star sizes, colors and background are artistic choices. The other project positions are seeded by repository name. The [procedural sky](../art/sky.cjs) can be regenerated with `node art/sky.cjs` and FFmpeg from the repository root. The profile uses a static SVG with an embedded sky. The comet travels over the daily contribution counts only inside the interactive atlas.

The Libra cover and its caption open the [pinned projects](https://myles-li.github.io/Myles-Li/atlas.html?pins=1). **Explore all projects** opens the full atlas. The five-point star counts GitHub stars on both screen sizes. Bright points in the constellation mark pinned projects. The mobile wordmark is a vector path. The blue planet is an imagined landscape. The sun rises below the lettering on the left, opposite the bright stars in the upper right. Cloud bands and patches of light follow the curve of the night side. Its [orbital sunrise](../art/horizon.cjs) is generated offline with `node art/horizon.cjs` and FFmpeg. Larger views use the same light lettering as the white hole where Segoe UI Light is available. The chart and interactive atlas include the Latin subset of [Manrope](https://fonts.google.com/specimen/Manrope) under the [SIL Open Font License](../docs/OFL-Manrope.txt). The map labels, figures and dates use the regular and italic Latin subsets of [Source Serif 4](https://github.com/adobe-fonts/source-serif) under the [SIL Open Font License](../docs/OFL-SourceSerif4.txt). Chinese labels in the chart use a small [Noto Serif SC subset](../art/subset.py) under the [SIL Open Font License](../docs/OFL-LibraCaption.txt). The workflow uses the checked-in subset. The charts make no external font requests.

[The generator](../art/observatory.py) reads public GitHub data. The [workflow](../.github/workflows/observatory.yml) checks for changes to the project list and pin order on a five-minute schedule. Either change triggers a redraw. Activity and repository statistics refresh hourly. Unchanged snapshots produce no commit. GitHub can delay scheduled runs and cache the images. [Run the workflow manually](https://github.com/Myles-Li/Myles-Li/actions/workflows/observatory.yml) to request a full refresh.

* The list includes public, non-fork projects from my account and my [AI](https://github.com/Myles-AI-Research), [math](https://github.com/Myles-Math-Research) and [physics](https://github.com/Myles-Physics-Research) organizations. Profile repositories are excluded. Stars received are summed across these projects. Each project counts once under its primary language.
* Pinned projects from this list follow the public pin order. The atlas uses the full names. On the profile some names have short display titles.
* The contribution graph covers the last 56 calendar days visible on the public profile. One ray represents an active day. Height shows the count. Gold marks the first and last days to reach the peak count. The streak is the longest run of active days in the period.
* Run `python art/test_observatory.py` for offline checks. Run `python art/observatory.py` to build a local snapshot in `observatory/`.

## Profile typography

Edit the English and Chinese copy in [profile.py](../art/profile.py) and the layout in [profile.css](../art/profile.css). Run `python art/profile.py` at the repository root. This rebuilds both READMEs and their SVGs. The illustrations use the visitor’s system fonts and include the full text in the image descriptions. Each link is a separate GitHub link. The diagrams need no JavaScript.

After changing the copy, check both color schemes and both languages. The image width follows the README column. GitHub selects the available height by viewport width. Test narrow web columns as well as the wider view in the mobile app. Project updates and new pins need no changes here.
