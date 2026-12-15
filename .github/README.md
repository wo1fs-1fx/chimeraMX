<!-- The About page: GitHub shows this on the repository's front page. The user manual is ../README.md; the web
page (GitHub Pages) is ../docs/index.html, and the pictures both use are in ../docs/about. -->

# chimeraMX

<p align="center">
  <img src="../docs/about/icon.png" width="160" alt="ChimeraMX icon: three triangles of white LEDs round four red ones, on a dark tile">
</p>

<p align="center"><strong>Drop a song in get a 3D audio visualizer.</strong></p>

ChimeraMX is part of the Chimera family of apps,
[Chimera](https://chimera.engineering). It was called Mixxer until version 57.

<img src="../docs/about/main-view.jpg" alt="ChimeraMX's main view: a red cable tunnel, with the song buttons and the preset gallery on the right">

Blender 5.2, rebuilt for one job. Its web page: <https://wo1fs-1fx.github.io/chimeraMX/>.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../docs/about/blender/blender_logo_no_socket_white.png">
    <img src="../docs/about/blender/blender_logo_no_socket_black.png" width="150" alt="Blender logo">
  </picture>
  <br>
  <sub>Built on Blender. <b>ChimeraMX is not an official Blender project</b> and is not affiliated with or endorsed by
  the Blender Foundation. Blender is a registered trademark of the Blender Foundation.</sub>
</p>

> **Mac only** (Apple Metal). Windows and Linux builds are planned for future releases.
>
> **Open source** ([GPL-3.0](../LICENSE)).

## Contents

- [How it works](#how-it-works) · [Screenshots](#screenshots) · [Preset Examples](#preset-examples)
- [Get it](#get-it) · [Demo song](#demo-song) · [License](#license) · [Credits](#credits)

## How it works

Drop a song in. In one go, ChimeraMX:

- **splits it into stems** (drums, bass, vocals and more),
- **finds the BPM, bars and sections**, and syncs camera spins or movements to the bpm (180 rotations every bar),
- **builds a 3D visualizer that reacts to the audio**: kick, snare, hats, bass and vocals can each drive motion, light and effects.

Then try any of **hundreds of presets**, each a whole scene in one click. Fine-tuning and editing are easy in the **Studio**
panel: your stems as tracks, a mixer, and camera cuts laid out on the bars.

## Screenshots

**The main view.** The visualizer, with the preset gallery beside it (the picture at the top of this page).

**The Studio.** Stems as tracks, the mixer, and cameras on the bars.

<img src="../docs/about/studio.jpg" alt="The Studio: tempo and key at the top, camera and stem tracks, the mixer, a monitor and the camera library">

**Preset Settings.** Colours, effects and motion, with speeds set in beats and bars.

<p align="center">
  <img src="../docs/about/preset-settings.jpg" width="360" alt="Preset Settings: hue, saturation and glow sliders, accent colours and effect controls">
</p>

## Preset Examples

Two-second loops from the app's own preset gallery.

<table>
  <tr>
    <td align="center"><img src="../docs/about/loops/cable-throat.gif" width="260" alt="Cable Throat"><br>Cable Throat<br><sub><a href="https://www.youtube.com/@TheDucky3D">Ducky 3D</a></sub></td>
    <td align="center"><img src="../docs/about/loops/contour-city.gif" width="260" alt="Contour City"><br>Contour City<br><sub><a href="https://www.youtube.com/@TheDucky3D">Ducky 3D</a></sub></td>
    <td align="center"><img src="../docs/about/loops/flash-flight-crt.gif" width="260" alt="Flash Flight CRT"><br>Flash Flight CRT<br><sub><a href="https://www.youtube.com/@mtranimation">MTR Animation</a></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="../docs/about/loops/fractal-field.gif" width="260" alt="Fractal Field"><br>Fractal Field<br><sub><a href="https://www.youtube.com/@BadNormals">Bad Normals</a></sub></td>
    <td align="center"><img src="../docs/about/loops/hologram-loop.gif" width="260" alt="Hologram Loop"><br>Hologram Loop<br><sub><a href="https://www.youtube.com/@BadNormals">Bad Normals</a></sub></td>
    <td align="center"><img src="../docs/about/loops/glitch-grid.gif" width="260" alt="Glitch Grid"><br>Glitch Grid<br><sub><a href="https://www.youtube.com/@TheDucky3D">Ducky 3D</a></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="../docs/about/loops/static-panels.gif" width="260" alt="Static Panels"><br>Static Panels<br><sub>Modular</sub></td>
    <td align="center"><img src="../docs/about/loops/isoline-canyon.gif" width="260" alt="Isoline Canyon"><br>Isoline Canyon<br><sub><a href="https://www.youtube.com/@TheDucky3D">Ducky 3D</a></sub></td>
    <td align="center"><img src="../docs/about/loops/core-bloom-dither.gif" width="260" alt="Core Bloom Dither"><br>Core Bloom Dither<br><sub><a href="https://www.youtube.com/@TheDucky3D">Ducky 3D</a></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="../docs/about/loops/corona-kaleido.gif" width="260" alt="Corona Kaleido"><br>Corona Kaleido<br><sub><a href="https://www.youtube.com/@IagoMotaVFX">Iago Mota</a></sub></td>
    <td align="center"><img src="../docs/about/loops/music-rings.gif" width="260" alt="Music Rings"><br>Music Rings<br><sub><a href="https://www.youtube.com/@mtranimation">MTR Animation</a></sub></td>
    <td align="center"><img src="../docs/about/loops/pixel-sort-hand.gif" width="260" alt="Pixel Sort Hand"><br>Pixel Sort Hand<br><sub><a href="https://www.youtube.com/@BadNormals">Bad Normals</a></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="../docs/about/loops/phase-rings.gif" width="260" alt="Phase Rings"><br>Phase Rings<br><sub>Modular</sub></td>
    <td align="center"><img src="../docs/about/loops/overcast-clouds.gif" width="260" alt="Overcast Clouds"><br>Overcast Clouds<br><sub><a href="https://www.youtube.com/@mtranimation">MTR Animation</a></sub></td>
    <td align="center"><img src="../docs/about/loops/eye-diagram.gif" width="260" alt="Eye Diagram"><br>Eye Diagram<br><sub>Modular</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="../docs/about/loops/strip-chart.gif" width="260" alt="Strip Chart"><br>Strip Chart<br><sub>Modular</sub></td>
    <td align="center"><img src="../docs/about/loops/rule-30.gif" width="260" alt="Rule 30"><br>Rule 30<br><sub>Modular</sub></td>
    <td align="center"><img src="../docs/about/loops/nixie-spectrum.gif" width="260" alt="Nixie Spectrum"><br>Nixie Spectrum<br><sub>FX Playlist*</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="../docs/about/loops/gyroid.gif" width="260" alt="Gyroid"><br>Gyroid<br><sub>FX Playlist*</sub></td>
    <td align="center"><img src="../docs/about/loops/veil.gif" width="260" alt="Veil"><br>Veil<br><sub>FX Playlist*</sub></td>
    <td align="center"><img src="../docs/about/loops/sierpinski.gif" width="260" alt="Sierpinski"><br>Sierpinski<br><sub>FX Playlist*</sub></td>
  </tr>
</table>

<sub>* Nixie Spectrum, Gyroid, Veil and Sierpinski come with the FX Playlist pack, which isn't part of this repository,
so a copy built from GitHub doesn't include them.</sub>

## Get it

ChimeraMX is built from this code on a Mac with Apple silicon and [Blender 5.2.2](https://www.blender.org/download/):

1. Download this repository (**Code › Download ZIP**, then unzip it) or clone it.
2. In Terminal, in its folder: `python3 build/build_app.py --blender /Applications/Blender.app` (the path of your
   Blender 5.2.2). It makes **ChimeraMX.app** in the same folder.
3. Open ChimeraMX.app and drop a song on it. The first time, it installs the stem splitter and the beat tracker
   with one click (about 430 MB).

The [manual](../README.md) has the rest.

## Demo song

[`Demo/Wraith - wo1fs (early demo).wav`](../Demo/Wraith%20-%20wo1fs%20%28early%20demo%29.wav) early demo song I made awhile back. 174 BPM

## License

ChimeraMX's code is free software under the [GNU General Public License, version 3 or later](../LICENSE): use it, change
it and share it, and keep what you share under the same license. The demo song and the logos are not covered by it,
and bundled third-party pieces keep their own licenses: see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

## Credits

Built on [Blender](https://www.blender.org).
The name under each loop is the artist the preset comes from, linked to their YouTube channel; Modular is ChimeraMX's own
set, and FX Playlist the pack noted under the loops. Stems are split with
[Demucs](https://github.com/facebookresearch/demucs) and beats are checked with
[Beat This!](https://github.com/CPJKU/beat_this). The typeface is [Archivo](https://github.com/Omnibus-Type/Archivo)
(SIL Open Font License), as in the rest of the Chimera family.
