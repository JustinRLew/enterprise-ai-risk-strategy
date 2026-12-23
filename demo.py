"""Exercise the static dashboard and capture a synthetic six-scene walkthrough."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright, expect

site=Path("site")
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start()

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME"))
    page=browser.new_page(viewport={"width":1360,"height":960})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    captions=[]

    def capture(caption):
        page.screenshot(path=Path(tmp)/f"scene{len(captions)}.png")
        captions.append(caption)

    detail=page.locator("#detail")
    summary=page.locator("#summary")
    expect(summary).to_contain_text("$88,000")
    expect(detail).to_contain_text("194 of 200")
    page.screenshot(path=site/"overview.png")
    capture("Two pilots fit the budget. Evidence review misses the accuracy threshold by two cases.")
    page.get_by_role("button", name="Policy lookup").click()
    expect(detail).to_contain_text("Limited expansion")
    page.screenshot(path=site/"review.png")
    capture("Policy lookup clears the review. Add one team and monitor citations weekly.")
    page.get_by_role("button", name="Dispute recommendations").click()
    expect(detail).to_contain_text("appeal process")
    capture("The highest modeled return comes with unresolved customer risk. Defer the proposal.")
    page.select_option("#rate","75")
    expect(summary).to_contain_text("$6,000")
    capture("At 75% realization, only evidence review has positive value. Its quality gap remains.")
    page.select_option("#rate","50")
    expect(summary).to_contain_text("Keep manual processes")
    capture("At half the expected capacity, neither eligible proposal covers its costs.")
    page.click("#reset")
    page.select_option("#budget","80000")
    expect(summary).to_contain_text("$28,000")
    capture("With an $80,000 cap, fund policy lookup alone. Export the decision for the committee.")
    with page.expect_download() as event:
        page.click("#export")
    result=json.loads(event.value.path().read_bytes())
    assert result["plan"]["ids"]==["policy"]
    assert result["pilots"][0]["expansion"]=="No rollout"
    for cap in ("80000","120000","200000","300000"):
        for rate in ("50","75","100"):
            page.select_option("#budget",cap)
            page.select_option("#rate",rate)
            expect(page.locator(".card")).to_have_count(3)
            expect(page.locator(".card").last).to_contain_text("Defer")
    page.click("#reset")
    page.set_viewport_size({"width":375,"height":812})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    player=browser.new_page(viewport={"width":1360,"height":1060})
    for i,caption in enumerate(captions):
        html=Path(tmp)/"frame.html"
        html.write_text(f"""<!doctype html><meta charset="utf-8"><style>
        body{{margin:0;background:#102f42;color:white;font:600 25px/1.25 Arial,sans-serif}}
        img{{display:block}}div{{height:100px;display:flex;align-items:center;padding:0 36px;gap:28px}}
        b{{color:#b3ddd6;white-space:nowrap}}</style><img src="scene{i}.png">
        <div><b>0{i+1} / 06</b>{caption}</div>""",encoding="utf8")
        player.goto(html.as_uri())
        player.screenshot(path=Path(tmp)/f"frame{i}.png")
    browser.close()
    subprocess.run([os.environ.get("FFMPEG","ffmpeg"),"-loglevel","error","-y","-framerate","1/6",
                    "-i",str(Path(tmp)/"frame%d.png"),"-vf","fps=24","-c:v","libx264",
                    "-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",
                    str(site/"walkthrough.mp4")],check=True)
server.shutdown()
