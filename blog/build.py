"""Render the public Markdown with the pinned, locally available Astro theme."""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
REVISION = "ce12d70effe2fb074cc0706c44f335d8120ff1a9"


def prepare(app):
    # All edits are to an ephemeral export, never the original checkout.
    config = app / "src/config"
    shutil.rmtree(config / "overrides")
    shutil.copytree(HERE / "overrides", config / "overrides")
    # Use the complete public profile without bundling the demo author's defaults.
    (config / "personalInfo.ts").write_text(
        'export { default as personalInfo } from "./overrides/personalInfo";\n')
    shutil.copytree(HERE / "posts", app / "content/posts")
    if (HERE / "images").is_dir():
        shutil.copytree(HERE / "images", app / "content/images")
    else:
        (app / "content/images").mkdir()
    # The theme's built-in profile, social feed and private-looking demos are not ours.
    for name in ("dynamic", "spec"):
        shutil.rmtree(app / "src/content" / name)
        shutil.copytree(HERE / name, app / "src/content" / name)
    (app / "src/pages/dynamic/comments.astro").unlink()  # external comment embed
    (app / "public/posts-summary.json").unlink()  # stale summaries for the template's posts
    shutil.rmtree(app / "public/assets/images/sponsor")
    shutil.rmtree(app / "public/gallery")
    if (HERE / "gallery").is_dir():
        shutil.copytree(HERE / "gallery", app / "public/gallery")
    gallery = json.loads((HERE / "data/gallery.json").read_text())
    (config / "galleryConfig.ts").write_text(
        'import type { GalleryConfig } from "@/types/galleryConfig";\n'
        'export const galleryConfig: GalleryConfig = ' + json.dumps(
            {"columnWidth": 240, **gallery}, ensure_ascii=False) + ";\n")

    (app / "src/icons").mkdir(exist_ok=True)
    shutil.copyfile(HERE / "cat.svg", app / "src/icons/cat.svg")
    shutil.copyfile(HERE / "render-icon.mjs", app / "render-icon.mjs")
    shutil.copyfile(HERE / "search.astro", app / "src/pages/search.astro")
    shutil.copyfile(HERE / "static.css", app / "src/styles/static.css")
    shutil.copyfile(HERE / "Search.svelte", app / "src/components/controls/Search.svelte")
    profile = app / "public/profile"
    profile.mkdir()
    for image in ("aervox.svg", "zenv.svg"):
        shutil.copyfile(HERE.parent / "assets" / image, profile / image)
    # Replace just the theme fixture data, retaining its selectors and type declarations.
    for name in ("diary", "friends", "timeline", "projects", "skills", "devices"):
        target = app / "src/data" / (name + ".ts")
        data = json.loads((HERE / "data" / (name + ".json")).read_text())
        pattern = r"(?ms)^((?:export )?const \w+: [^\n]+? = )(?:\[.*?^\]|\{.*?^\});"
        text, count = re.subn(pattern, lambda m: m[1] + json.dumps(data, ensure_ascii=False) + ";",
                              target.read_text(), count=1)
        if not count:
            raise RuntimeError(f"Missing data declaration in {target.name}")
        target.write_text(text)
    shutil.copyfile(HERE / "data/anime.json", app / "public/anime-list.json")
    # Serve the runtime files only, without editor projects or unused source layers.
    model = app / "public/pio/models/spine/firefly"
    shutil.rmtree(model / "images")
    (model / "1310.spine").unlink()
    shutil.rmtree(model / "audio")
    (app / "public/pio/README.md").unlink()
    # No public comment server or application credentials are needed.
    # Avoid exposing private repository URLs in the public feed metadata.
    rss = app / "src/pages/rss.xml.ts"
    atom = app / "src/utils/feed-utils.ts"
    rss.write_text(re.sub(r"<templateThemeUrl>.*?</templateThemeUrl>", "", rss.read_text())
                   .replace("formatDateI18nWithTime(new Date())", "new Date().toUTCString()"))
    atom.write_text(re.sub(r'<generator uri="[^"]+">', "<generator>", atom.read_text()))
    subprocess.run(["git", "apply", "--no-index", HERE / "static.patch"], cwd=app, check=True)


def build(engine, output):
    if output.exists():
        raise SystemExit(f"Output already exists. Choose a new destination: {output}")
    with tempfile.TemporaryDirectory(prefix="static-blog-") as temporary:
        root = Path(temporary)
        archive = root / "source.tar"
        subprocess.run(["git", "-C", engine, "archive", "--output", archive, REVISION,
                        "MizukiCanFly", "package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml",
                        "vendor", "packages", "scripts/check-workspace.py", "witchcat-cn-master/scripts"],
                       check=True)
        with tarfile.open(archive) as files:
            files.extractall(root, filter="data")
        app = root / "MizukiCanFly"
        prepare(app)
        env = dict(os.environ, CI="1", ASTRO_TELEMETRY_DISABLED="1")
        for name in ("CF_WORKERS", "SITE_BUILD_OUT_DIR", "PUBLIC_WALINE_SERVER_URL"):
            env.pop(name, None)
        subprocess.run(["pnpm", "install", "--frozen-lockfile"], cwd=root, env=env, check=True)
        subprocess.run(["node", "render-icon.mjs"], cwd=app, env=env, check=True)
        subprocess.run(["node", "scripts/build-blog.mjs"], cwd=app, env=env, check=True)
        dist = app / "dist"
        (dist / ".nojekyll").touch()
        for name in ("LICENSE", "LICENSE.MIT", "NOTICE"):
            shutil.copyfile(app / name, dist / name)
        subprocess.run([sys.executable, HERE / "check.py", dist], check=True)
        shutil.copytree(dist, output)


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 3:
        raise SystemExit("Usage: python3 blog/build.py ENGINE_CHECKOUT [NEW_OUTPUT_DIRECTORY]")
    build(Path(sys.argv[1]).resolve(), Path(sys.argv[2]) if len(sys.argv) == 3 else HERE.parent / "docs")
