# White Hole

[Open the live view](https://myles-li.github.io/Myles-Li/) · [Read the fragment shader](../docs/field.glsl) · [See the profile](https://github.com/Myles-Li)

The view is an artistic interpretation of a rotating white hole. It uses a procedural star field, a bent luminous disk and repeated images of the sky. The inner rings get closer together toward their outer edge. The slider changes how many images fit into that space. This visual approximation makes no claim to solve the Kerr geodesic equations.

## Original work and references

The shader, renderer, interface and profile graphics were developed independently for this profile with OpenAI Codex. No shader code, textures, footage or frames were copied from the reference works.

* [Baopinsui’s real-time Kerr white hole video](https://www.bilibili.com/video/BV1oVRHBsExz/) inspired the layered rings and the changing appearance of the disk.
* The [NPGS shader](https://github.com/baopinshui/NPGS/blob/HEAD/NPGS/Sources/Engine/Shaders/BlackHole_common.glsl) was consulted for the idea of continuing light paths across horizons. This project generates an image directly from screen coordinates.
* [Kerr Newman Black Hole on Shadertoy](https://www.shadertoy.com/view/wXdfzj) was the initial reference suggested for the project. Its source was not used.

## Running it

From the repository root, serve the viewer with `python -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [localhost](http://127.0.0.1:8000/). Press **Start live view** to initialize WebGL 2. Drag to change the viewing angle. Use the wheel or the zoom slider to move closer. Pause to render a single higher-resolution frame. **Explore a project** draws from the [public project index](https://github.com/Myles-Li/Myles-Li/tree/orbits) without repeating a project until the list runs out.

The profile banner is pre-rendered at 1680 × 588. Its 68 frames play twice. Narrow windows and reduced-motion browsers get the still version. No WebGL runs on the GitHub profile. On Windows, with Python, Pillow, ModernGL, OpenGL 3.3 and Segoe UI Light installed, run `python whitehole/render.py 68` from the repository root to regenerate both WebP images and the viewer cover. The font file is read locally. It is not distributed.

## Public activity

[The generator](../art/observatory.py) reads the public GitHub calendar and public repositories. The [workflow](../.github/workflows/observatory.yml) refreshes the `orbits` branch daily and can be run manually from Actions. It keeps the previous snapshot on a failed fetch. The language counts are counts of repositories by primary language. Forks and this profile repository are excluded from the project list.
