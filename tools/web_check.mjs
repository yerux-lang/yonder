// Drives tools/window_demo.yx, built by tools/web_build.sh, in a headless Chromium: clicks, keys, the wheel and the
// clipboard through the debugging protocol, what the program prints, and captures of the canvas. Needs Node 22 or
// later and Chromium (CHROMIUM).
//   node tools/web_check.mjs DIRECTORY [DIRECTORY_FOR_CAPTURES]
import { spawn } from 'node:child_process'
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const [directory, shots = mkdtempSync(join(tmpdir(), 'web-shots-'))] = process.argv.slice(2)
if (!directory) { console.error('usage: node tools/web_check.mjs DIRECTORY [CAPTURES]'); process.exit(2) }
mkdirSync(shots, { recursive: true })
const profile = mkdtempSync(join(tmpdir(), 'web-profile-'))
const children = []
const pause = ms => new Promise(done => setTimeout(done, ms))
let fails = 0
const expect = (what, got, want) => {
  if (got === want) console.log(`ok   ${what}`)
  else { console.log(`FAIL ${what}: got ${JSON.stringify(got)}, expected ${JSON.stringify(want)}`); fails++ }
}
async function until(what, test, limit = 20000) {
  for (const end = Date.now() + limit; Date.now() < end; await pause(50)) {
    const value = await test()
    if (value) return value
  }
  throw new Error(`timed out waiting for ${what}`)
}

try {
  const server = spawn('python3', [join(dirname(fileURLToPath(import.meta.url)), '..', 'web', 'serve.py'), directory, '0'])
  children.push(server)
  let url = ''
  server.stdout.on('data', data => { url += data })
  await until('the server', () => url.includes('\n'))
  const browser = spawn(process.env.CHROMIUM || 'chromium', ['--headless=new', '--disable-gpu', '--no-first-run',
    '--no-default-browser-check', '--disable-extensions', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
    '--window-size=640,480', 'about:blank'], { stdio: 'ignore' })
  children.push(browser)
  const port = await until('the browser', () => {
    try { return readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0] } catch { return '' }
  })
  const target = await until('a page', async () =>
    (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'))
  const socket = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((done, failed) => { socket.onopen = done; socket.onerror = failed })
  let next = 0
  const waiting = new Map()
  const said = []
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data)
    if (message.id) {
      const [done, failed] = waiting.get(message.id)
      waiting.delete(message.id)
      message.error ? failed(new Error(message.error.message)) : done(message.result)
    } else if (message.method === 'Runtime.consoleAPICalled') {
      said.push(message.params.args.map(a => a.value).join(' '))
    } else if (message.method === 'Runtime.exceptionThrown') {
      said.push('exception ' + (message.params.exceptionDetails.exception?.description ?? ''))
    }
  }
  const send = (method, params = {}) => new Promise((done, failed) => {
    waiting.set(++next, [done, failed])
    socket.send(JSON.stringify({ id: next, method, params }))
  })
  const evaluate = async expression =>
    (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value

  await send('Runtime.enable')
  await send('Page.enable')
  await send('Browser.grantPermissions', { permissions: ['clipboardReadWrite', 'clipboardSanitizedWrite'] }).catch(() => {})
  await send('Page.navigate', { url: url.trim() })
  const drawn = () => evaluate(`(() => { const c = document.getElementById('window'); if (!c || c.width !== 320) return false;
    return c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some((v, i) => i % 4 === 3 && v === 255) })()`)
  await until('the first picture', drawn)
  await pause(500)

  // what the program has printed since the last call
  let read = 0
  const output = async (wait = 500) => { await pause(wait); const fresh = said.slice(read); read = said.length; return fresh.join(' ') }
  const capture = async name => {
    const { data } = await send('Page.captureScreenshot', { clip: { x: 0, y: 0, width: 320, height: 240, scale: 2 } })
    writeFileSync(join(shots, `${name}.png`), Buffer.from(data, 'base64'))
  }
  const pixel = (x, y) => evaluate(
    `Array.from(document.getElementById('window').getContext('2d').getImageData(${x}, ${y}, 1, 1).data).join()`)
  const mouse = (type, x, y, extra = {}) => send('Input.dispatchMouseEvent', { type, x, y, button: 'left', ...extra })
  const click = async (x, y) => { await mouse('mousePressed', x, y, { clickCount: 1 }); await mouse('mouseReleased', x, y, { clickCount: 1 }) }
  const key = async (name, { text = '', modifiers = 0, code = 0 } = {}) => {
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: name, text, modifiers, windowsVirtualKeyCode: code })
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: name, modifiers, windowsVirtualKeyCode: code })
  }
  const type = async words => { for (const ch of words) await key(ch, { text: ch }) }

  await capture('1-start')
  await output(0)
  await click(20, 40)
  expect('a click on the button', await output(), 'add=')
  await key('n', { modifiers: 2, code: 78 })
  expect('the chord of the program', await output(), 'add=')
  await click(20, 72)
  await type('Héllo')
  expect('typing in the field', await output(), 'name=H name=Hé name=Hél name=Héll name=Héllo')
  await key('Backspace', { code: 8 })
  expect('Backspace', await output(), 'name=Héll')
  await capture('2-typed')
  await key('a', { modifiers: 2, code: 65 })
  await key('c', { modifiers: 2, code: 67 })
  await pause(300)
  expect('copy reaches the clipboard of the browser', await evaluate('navigator.clipboard.readText()'), 'Héll')
  await evaluate(`(() => { const data = new DataTransfer(); data.setData('text/plain', ' y ñ')
    document.getElementById('window').dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, cancelable: true })) })()`)
  expect('paste replaces the selection', await output(), 'name= y ñ')
  await click(84, 104)
  const level = await output()
  expect('a click on the range track', /^level=\d+$/.test(level), true)
  await mouse('mousePressed', 84, 104, { clickCount: 1 })
  await mouse('mouseMoved', 160, 104, { buttons: 1 })
  await mouse('mouseReleased', 160, 104, { clickCount: 1 })
  expect('a drag of the range', (await output()).endsWith('level=10'), true)
  await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 40, y: 150, deltaX: 0, deltaY: 300 })
  expect('the wheel scrolls the list', /^list=\d+$/.test(await output()), true)
  await capture('3-used')
  expect('the background is painted', (await pixel(310, 5)).endsWith(',255'), true)
  await key('Escape', { code: 27 })
  expect('the program is still running', await output(), '')
  await evaluate('window.yonder.close()')
  expect('closing ends the loop of the program', (await output(1000)), 'closed count=2 name= y ñ level=10 exit 0')
  expect('no error was reported', said.some(line => line.startsWith('exception') || line.startsWith('panic')), false)
  console.log(said.filter(line => line.startsWith('panic') || line.startsWith('exception')).join('\n'))
  socket.close()
} catch (error) {
  console.log(`FAIL ${error.message}`)
  fails++
} finally {
  for (const child of children.reverse()) child.kill()
  await pause(500)
  rmSync(profile, { recursive: true, force: true })
}
console.log(`web_check: captures in ${shots}`)
console.log(fails ? `web_check: ${fails} failure(s)` : 'web_check: ok')
process.exit(fails ? 1 : 0)
