<p align="center">
  <img src="docs/images/readme/rottiboo.png" width="140" alt="Rottiboo, the av-kit pup: a pixel-art Rottweiler puppy sitting in a sunny meadow">
</p>

<h1 align="center">av-kit</h1>

<p align="center">
  <b>Save a video. Hear your text. Make a file smaller. Mark a screenshot.</b><br>
  One Windows app does these jobs on your own PC.<br>
  No account and no ads.
</p>

<p align="center">
  <a href="https://github.com/matbanik/av-kit/releases"><b>Download for Windows</b></a> (10 or 11, 64-bit)
  ·
  <a href="#install">Install</a>
  ·
  <a href="#let-your-ai-assistant-drive-it">Use it from your AI assistant</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/hero-light.png">
    <img src="docs/images/readme/hero-dark.png" width="860" alt="The av-kit Downloader: the URL box with the Add button, quality set to 1080p, and a queue of five Blender open movies. Big Buck Bunny shows Done. Sintel shows 58% complete at 13.0 MB/s. Three more wait in the queue">
  </picture>
</p>

You want to keep a talk, hear an article, send a short clip and show a screenshot with an
arrow. Usually that means a download site with ads, a paid voice service, a converter and a
screenshot tool.

av-kit does these jobs in one window. Each section below starts with the problem, then
shows the steps.

## Install

1. Download **`av-kit-Setup-<version>.exe`** from the [Releases page](https://github.com/matbanik/av-kit/releases).
   It runs on Windows 10 and 11 (64-bit).
2. Run the file. The installer is not code-signed. If Windows SmartScreen shows a warning,
   click **More info**, then **Run anyway**.
3. Open av-kit.

FFmpeg is in the installer. Each page has a **How it works** panel. You can change each
output folder in **Settings** (<kbd>Ctrl</kbd>+<kbd>,</kbd>).

## Downloader

**The problem.** Download sites show ads and false Download buttons. Command-line tools
need commands that you must remember.

**With av-kit.** You paste a link and click two buttons.

1. Press <kbd>Ctrl</kbd>+<kbd>1</kbd>.
2. Paste a YouTube link in the **URL** box and click **Add**.
3. Select a **Quality**, or select **Audio Only**.
4. Click **Start**.
5. When the row shows **Done**, click **Open file**.

The queue shows the progress, the speed and the size of each file. The screen is the one at
the top of this page. Files go to `Downloads\av-kit`.

**Note:** When YouTube limits the quality, av-kit holds those downloads and tells you why.
It does not give you a lower quality without a warning.

## Text to speech

**The problem.** Cloud voice services count each character and need an account. Local voice
tools frequently need a graphics card and a long setup.

**With av-kit.** The voice model runs on the processor of your PC. You do not need an
account or a graphics card.

1. Press <kbd>Ctrl</kbd>+<kbd>3</kbd>.
2. The first time, click **Get** to download a voice model. Then click **Load**.
3. Type or paste your text.
4. Select a voice and a speed.
5. Click **Generate**.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/tts-light.png">
    <img src="docs/images/readme/tts-dark.png" width="880" alt="The Text to speech page with a 38-word note in the text box. The ONNX FP32 voice model runs on the CPU. The voice is af_heart at 1.0x speed, and the format is MP3">
  </picture>
</p>

av-kit saves the audio as an MP3 file in `Documents`.

**Note:** You download the voice model one time. After that, text to speech works offline.

## Convert

**The problem.** A video is too large to send. FFmpeg can make it smaller, but its commands
are hard to remember.

**With av-kit.** You select a task and a preset. FFmpeg is in the installer.

1. Press <kbd>Ctrl</kbd>+<kbd>4</kbd>.
2. Select a task:
   - **Compress** makes the file smaller.
   - **Cut** keeps one section.
   - **Extract** keeps only the audio.
3. For **Compress**, select a preset: **Archival**, **High Quality**, **Balanced**,
   **Sharing** or **Mobile**.
4. Drop the file on the page, then click **Add**.
5. Click **Start**.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/convert-light.png">
    <img src="docs/images/readme/convert-dark.png" width="880" alt="The Convert page with the Compress task, the NVIDIA NVENC encoder and the Sharing preset. The queue has four jobs. A cut of Big Buck Bunny shows Done. A compress job shows 70% complete. An extract job and a second compress job wait">
  </picture>
</p>

Files go to `Videos\av-kit`. av-kit uses the video encoder of your graphics card when it
finds one.

**Note:** A preset does not give an exact file size. The presets go from the highest
quality (**Archival**) to the smallest file (**Mobile**). If the result is too large, use
the next preset.

## Capture

**The problem.** You want to show a person something on your screen. First you must hide
the private details and point at the correct button. That frequently needs a second program.

**With av-kit.** One key takes the screenshot, and the editor has the marks that you need.

1. Press <kbd>F2</kbd> in any app. av-kit must be running, but it can stay in the tray.
2. Drag a region of the screen.
3. Add arrows, boxes, highlights, text and step numbers.
4. Cover or pixelate the private details.
5. Click **Save**.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/capture-light.png">
    <img src="docs/images/readme/capture-dark.png" width="880" alt="The Capture editor with a screenshot of the download queue. Step 1 and the text Paste the link here are in the URL box. Step 2 has an arrow to a box around the Add button. One title has a highlight and a second title has a pixelate mark">
  </picture>
</p>

Files go to `Pictures\av-kit`.

## Channel transcripts

**The problem.** Most transcript tools work on one video at a time, or sell credits. Fast
requests for many videos can cause YouTube to block your address.

**With av-kit.** You add a channel one time. av-kit saves the captions of each video as a
text file that you can search. It also makes combined files that you can give to an AI chat.

1. Press <kbd>Ctrl</kbd>+<kbd>2</kbd>.
2. Paste the channel link and click **Add**.
3. Click **Start**.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/readme/transcript-light.png">
    <img src="docs/images/readme/transcript-dark.png" width="880" alt="The Transcript page with three sample channels. The first shows Done with 24 of 24 transcripts. The second shows Processing at 18 of 43, with one request each 120 seconds. The third shows Pending">
  </picture>
</p>

Files go to `Documents\Transcripts`. Each file has a link to its video.

**Note:** av-kit is slow on purpose. By default it sends one request each 120 seconds, so
100 videos take more than three hours. You can change the rate in **Settings**.

## Let your AI assistant drive it

**The problem.** An AI assistant cannot watch a video or see your screen.

**With av-kit.** av-kit includes an [MCP](https://modelcontextprotocol.io) server. MCP is
the standard that connects tools to assistant apps. Claude Desktop, Claude Code, Cursor,
Codex and other apps can then use av-kit:

> "Download this talk at 720p, then get the transcripts for the whole channel."
>
> "Read this paragraph aloud and save it as an MP3."

1. Open **Settings → MCP** in av-kit.
2. Copy the setup prompt for your assistant.
3. Give the prompt to your assistant.

Keep av-kit running while your assistant uses it. It can stay in the tray.

<details>
<summary>Set it up by hand</summary>

Add this to the MCP config file of your assistant. Replace `YOU` with your Windows user name.
For Claude Desktop, the file is `%APPDATA%\Claude\claude_desktop_config.json`. For Cursor,
the file is `%USERPROFILE%\.cursor\mcp.json`. Codex uses a different (TOML) format, so use
the Settings → MCP prompt there.

```json
{
  "mcpServers": {
    "avkit": {
      "command": "C:\\Users\\YOU\\AppData\\Local\\Programs\\av-kit-ui\\av-kit.exe",
      "args": ["C:\\Users\\YOU\\AppData\\Local\\Programs\\av-kit-ui\\resources\\mcp-server\\index.mjs"],
      "env": { "ELECTRON_RUN_AS_NODE": "1" }
    }
  }
}
```

</details>

av-kit only reads from YouTube. Its assistant tools cannot upload. A tool that deletes or
overwrites files asks you first. The text that you type to your assistant goes through the
service of that assistant, under its own privacy terms.

## Keyboard

<kbd>Ctrl</kbd>+<kbd>K</kbd> opens **Commands**. <kbd>Ctrl</kbd>+<kbd>1</kbd> to
<kbd>5</kbd> change the page. <kbd>Ctrl</kbd>+<kbd>,</kbd> opens Settings.

## Updates

From 0.1.0-rc.6, av-kit asks GitHub for the newest release of this repository. It asks one
time each week. You can change this to one time each month, or to never, in
**Settings → Updates**.

- The request has no identifier. It shows only what each web request shows: your address
  and a user agent.
- A newer version downloads in the background. Then Settings shows **Restart and update**.
- The installer is not code-signed. av-kit trusts an update when its SHA-512 agrees with
  the value in the `latest.yml` file of the release. av-kit gets that file through HTTPS.
  Thus the person who controls the releases of this repository controls what av-kit installs.
- Releases before rc.6 do not have these files. If you have rc.5 or earlier, install a
  newer release manually one time.

## Build from source

You need Windows 10 or 11 (64-bit), [Node.js](https://nodejs.org),
[uv](https://docs.astral.sh/uv/), FFmpeg on your `PATH`, and the
[.NET 8 SDK](https://dotnet.microsoft.com/download/dotnet/8.0) for the F2 region picker.

```powershell
git clone https://github.com/matbanik/av-kit.git
cd av-kit
uv sync --all-packages
pwsh tools/fetch_deno_windows.ps1
cd ui
npm install
npm run build:picker
npm run dev
```

<details>
<summary>Building the installer</summary>

`npm run dist` (in `ui`) builds `ui\dist\av-kit-Setup-<version>.exe`. It packs three things
that must exist first:

1. **The backend:** from the repo root, `uv run python tools/package_backend.py` builds
   `packaging\dist\avkit-backend` with PyInstaller.
2. **FFmpeg:** `tools\fetch_ffmpeg_windows.ps1` downloads the pinned build,
   `n8.1.3-27-g8dca1586f4`, into `packaging\ffmpeg-win64`. If the pinned link does not work, pass
   a current [BtbN win64 GPL build](https://github.com/BtbN/FFmpeg-Builds/releases) with `-Url`
   and its `-Sha256`. If you share an installer made with a different build, you need to provide
   that build's source too. `tools\assemble_ffmpeg_source.py` collects the pinned build's.
3. **The MCP server's packages:** `npm install` in `mcp-server`.

</details>

## Built on

[yt-dlp](https://github.com/yt-dlp/yt-dlp) ·
[youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) ·
[Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) ·
[FFmpeg](https://ffmpeg.org) ·
[FastAPI](https://fastapi.tiangolo.com) ·
[Electron](https://www.electronjs.org) ·
[React](https://react.dev)

Licenses for the bundled components are in [THIRD_PARTY_NOTICES.md](packaging/THIRD_PARTY_NOTICES.md).

## Use it kindly

av-kit is for personal use with content that you have the right to save. Examples are your
own uploads, Creative Commons videos and lectures that you have permission to keep offline.
Please respect creators and the YouTube Terms of Service. av-kit never uploads anything.

## Credits

The queues in the screenshots list the titles of five Blender open movies, © Blender
Foundation and Blender Studio, [blender.org](https://www.blender.org). *Big Buck Bunny*, *Sintel* and
*Tears of Steel* have the [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) license.
*Spring* and *Sprite Fright* have a Creative Commons Attribution (CC BY) license.

The Capture screenshot shows one small frame of *Big Buck Bunny*, © copyright 2008, Blender
Foundation, [www.bigbuckbunny.org](https://www.bigbuckbunny.org).

The channel names in the Transcript screenshot are samples.

Rottiboo, the pup, is av-kit's mascot.

## License

The license of av-kit's own code is the [MIT License](LICENSE). Bundled components keep
their own licenses. [THIRD_PARTY_NOTICES.md](packaging/THIRD_PARTY_NOTICES.md) lists them. The
license of the FFmpeg in the installer is the GPL, version 3. Each release includes the
complete FFmpeg source as an attachment.
