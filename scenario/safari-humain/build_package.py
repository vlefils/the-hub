"""Assemble the v1 backup served by the Hub's scenario library."""
import base64
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / "mj-dualscreen/scenarios/safari-humain.mjscreen"
TITLE = "Vous avez accepté les conditions — Safari humain"
EDITION = "2026-12-10T18:00:00Z"
VIEW = {"zoom": 1, "x": 0, "y": 0}
MEDIA = re.compile(r"!\[([^\]\n]+)\]\((images/[^)]+)\)|^\[plan-[\w-]+\]: (images/\S+) \"([^\"\n]+)\"$", re.M)


def build():
    assets = {}
    scenes = []
    book = (ROOT / "seance-mj.md").read_text(encoding="utf-8")
    for order, chapter in enumerate(re.split(r"(?=^## \d{2} · )", book, flags=re.M)[1:]):
        scene_id = f"scene-safari-{order:02d}"
        gallery, maps = [], []

        def link(match):
            alt, figure, plan, legend = match.groups()
            path = ROOT / (figure or plan)
            asset_id = f"safari-{path.stem}"
            if asset_id not in assets:
                with Image.open(path) as image:
                    width, height = image.size
                    mime = Image.MIME[image.format]
                    image.verify()
                data = base64.b64encode(path.read_bytes()).decode("ascii")
                assets[asset_id] = dict(id=asset_id, name=alt or legend, type=mime,
                                        width=width, height=height, createdAt=EDITION,
                                        data=f"data:{mime};base64,{data}")
            if figure:
                gallery.append(asset_id)
                return f"![{alt}](asset:{asset_id})"
            maps.append(dict(id=f"map-{asset_id}", name=legend, assetId=asset_id,
                             outsideRevealed=True, zones=[], strokes=[], viewport=VIEW))
            return ""

        text = MEDIA.sub(link, chapter.strip())
        text = text.replace("../../mj-dualscreen/scenarios/safari-humain-fiches.pdf",
                            "./scenarios/safari-humain-fiches.pdf")
        scenes.append(dict(id=scene_id, name=chapter.splitlines()[0][3:], sortOrder=order,
                           scenarioTheme="cyberpunk", scenarioMarkdown=text,
                           mapAssetId=maps[0]["assetId"] if maps else None, maps=maps,
                           activeMapId=None, galleryAssetIds=gallery, activeImageId=None,
                           imageViewports={}, panelVisible=True, panelWidth=38,
                           outsideRevealed=True, zones=[], strokes=[], viewport=VIEW, updatedAt=EDITION))
    assert len(scenes) == 6 and len(assets) == 10
    assert scenes[1]["galleryAssetIds"] == ["safari-trois-cibles"]
    assert [(len(s["maps"]), len(s["galleryAssetIds"])) for s in scenes[2:5]] == [(1, 2)] * 3
    manifest = dict(format="ecran-du-mj", version=1, exportedAt=EDITION,
                    scenario=dict(name=TITLE, lastSceneId=scenes[0]["id"]),
                    scenes=scenes, assets=list(assets.values()))
    OUT.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    build()
