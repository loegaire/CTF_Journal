# 71 Quarantine Zone Perimeter — state

Photo: artifacts/openfiles/71_wowww.png (1641x638, RGBA, no EXIF/stego).
Desc: "The picture was taken from outside the wall... the sign that would have told you was cut out of the frame... the survivors never marked their camps; they marked what stood beside them. Look past the wall, and find the one place nearby that everyone in this city could name." Flag: BYPASS_CTF{CODE}; hint: "Code = Map code".

Findings:
- Yandex reverse image search (works via browser; Google Lens+Tineye blocked by captcha/CF from this IP):
  similar Google Maps photo AF1QipNg88... (fetchable at lh3 ... =w1920-k) belongs to listing
  "Vivekananda Chhatrabasa, BOSE(Utkal)" — Professors Colony, Cuttack, Odisha 753007
  (BOSE = Bhubanananda Orissa School of Engineering, SCB Medical Rd, Cuttack 20.47787,85.89470; plus code FVHV+4V).
  Listing also on 2pos.in/128950/13274 & directmap.in/6637 & biashara.cybo.com (all CF-blocked).
  Google Maps no longer has that listing (search returns Vivekananda Ashram Ring Rd FVHJ+GGJ, BOSE college...).
- Our image is NOT an exact crop of the Yandex-matched photo (NCC ~0.25-0.44 only) — matched as similar image.
- Local VLM (ollama qwen2.5vl:3b / moondream) descriptions are inconsistent; trustworthy: street, pink/reddish wall, trees, sidewalk, people walking with backpacks, cars/motorcycles. (Leading question about "clock tower" gave a hallucinated clock tower — ignore.)
- Photo file comments: "fyi these images are ai generated" (from 64 desc only).

Tried & rejected flags (all incorrect):
 plus codes (short + 7MG7-full): SCB FVCV+P5, Stadium FVJ9+9C, Fort FVM8+R37, Chandi FVG7+V2,
 BOSE FVHV+4V, Ashram FVHJ+GGJ, Hostel FVGV+QCR, Maritime FVHW+HFF, ClockTower FV9R+3J,
 Ravenshaw FV7W+3X, HighCourt FV75+W7P, NetajiMuseum FVC8+2P; and a few "xxx Kataka" forms.
 mapcodes (api.mapcode.com): MKNF.7Z9(SCB), NQWTD.MGV0, MKN7.W3F(BOSE), MKN5.P1B(Fort), MKN5.XNQ(Stadium), MKNC.22V(Chandi).

Ideas remaining: figure out the actual "place everyone in this city could name" (maybe via better photo ID),
 exact code format ("Map code" might be something else), or use Google Lens through another IP/proxy.
