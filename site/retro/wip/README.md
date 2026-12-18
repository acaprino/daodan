# Lavoro temporaneo (da togliere prima del merge)

Materiale di lavoro dello sfondo dell'hero di `retro/`. Non fa parte del sito: cancellare questa cartella prima di unire la PR.

- `scelta/`: la pagina di scelta, cioè l'hero vero con una barra in basso che cambia lo sfondo (A, B, C nell'indirizzo, `#a`, `#b`, `#c`). Contiene le tre varianti del grafo isometrico a scatti (`IsoGraph`, componente WGSL scritto con `defineShader`) e una riga che dice se WebGPU gira e perché no. La variante scelta (B, «Due piani») è già in `retro/retro.js`, con in più la dissolvenza e la maschera sull'area del disegno.
- `prove/`: gli script di controllo usati in sessione (Playwright con WebGPU reale su SwiftShader, sotto `xvfb-run`):
  - `herobg.mjs out w h [motion|reduce|nogpu] tempi`: screenshot e stato degli shader;
  - `mct.mjs out w h attesa` + `contrast2.py out '<riquadri>'`: nasconde il testo, mette in pausa e misura il contrasto dello sfondo sotto lede, kicker, h1, didascalia e readout;
  - `pause.mjs`: la Pausa ferma lo sfondo fotogramma per fotogramma e lo riprende;
  - `shot.mjs dir`: quattro viste (1440, 390, senza script, movimento ridotto), errori e scorrimento laterale;
  - `pick.mjs w h a,b,c`: rende le varianti della pagina di scelta.

Si servono da `site/` con `python3 -m http.server 8765`; WebGPU in Chromium: `--enable-unsafe-webgpu --enable-features=Vulkan --use-vulkan=swiftshader --use-webgpu-adapter=swiftshader --disable-vulkan-surface`, non headless.
