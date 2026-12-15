// M10.55: headless Edge + CDP ekran görüntüsü. Kullanım: node shot.mjs <url> <outPrefix> <selector>
// Edge önceden --remote-debugging-port=9333 ile başlatılmış olmalı. Açık/koyu: prefers-color-scheme öykünmesi; 1280 ve 390 px.
import { writeFileSync } from 'node:fs'

const [url, out, selector] = process.argv.slice(2)
const target = await (await fetch('http://127.0.0.1:9333/json/new?about:blank', { method: 'PUT' })).json()
const ws = new WebSocket(target.webSocketDebuggerUrl)
await new Promise((r) => ws.addEventListener('open', r, { once: true }))
let id = 0
const pending = new Map()
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) } })
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const evaluate = async (expr) => (await send('Runtime.evaluate', { expression: expr, returnByValue: true })).result?.result?.value

for (const width of [1280, 390]) {
  for (const scheme of ['light', 'dark']) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 })
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
    await send('Page.navigate', { url })
    for (let i = 0; i < 40 && !(await evaluate(`!!document.querySelector(${JSON.stringify(selector)})`)); i++) await sleep(250)
    await sleep(500)
    const box = await evaluate(`(() => { const r = document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height } })()`)
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true,
      clip: { x: Math.max(0, box.x - 8), y: Math.max(0, box.y - 8), width: Math.min(width, box.w + 16), height: box.h + 16, scale: 1 } })
    writeFileSync(`${out}_${width}_${scheme}.png`, Buffer.from(shot.result.data, 'base64'))
    console.log('saved', `${out}_${width}_${scheme}.png`, Math.round(box.h))
  }
}
ws.close()
