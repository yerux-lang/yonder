// The page of a Yonder program (src/window_web.yx): starts the module in a worker, paints what it sends into the
// canvas and writes the events of the page where the program waits for them.
const layout = { control: 4, slots: 256, fields: 8, textRoom: 256, pastedRoom: 65536 }
layout.recordsAt = 4 * layout.control
layout.textsAt = layout.recordsAt + 4 * layout.slots * layout.fields
layout.pastedAt = layout.textsAt + layout.slots * layout.textRoom
const bytes = layout.pastedAt + layout.pastedRoom

// the names yonder gives keys, where the browser's differ
const names = { ArrowLeft: 'Left', ArrowRight: 'Right', ArrowUp: 'Up', ArrowDown: 'Down', ' ': 'Space' }

export async function open(url, canvas, { log = () => {}, exited = () => {}, env = {} } = {}) {
  if (!self.crossOriginIsolated) throw new Error('the page needs the headers that allow shared memory (web/serve.py)')
  const shared = new SharedArrayBuffer(bytes)
  const control = new Int32Array(shared, 0, layout.control)
  const records = new Int32Array(shared, layout.recordsAt, layout.slots * layout.fields)
  const texts = new Uint8Array(shared, layout.textsAt, layout.slots * layout.textRoom)
  const pasted = new Uint8Array(shared, layout.pastedAt, layout.pastedRoom)
  const encoder = new TextEncoder()
  const context = canvas.getContext('2d')
  const worker = new Worker(new URL('./worker.mjs', import.meta.url), { type: 'module' })

  // kind, x, y, rows, held keys, name length, text length; an event that finds no room is dropped
  const push = (kind, { x = 0, y = 0, rows = 0, held = 0, name = '', text = '' } = {}) => {
    const head = Atomics.load(control, 0)
    if (((head - Atomics.load(control, 1)) | 0) >= layout.slots) return
    const slot = (head >>> 0) % layout.slots
    const first = encoder.encode(name).subarray(0, layout.textRoom)
    const second = encoder.encode(text).subarray(0, layout.textRoom - first.length)
    texts.set(first, slot * layout.textRoom)
    texts.set(second, slot * layout.textRoom + first.length)
    records.set([kind, x, y, rows, held, first.length, second.length], slot * layout.fields)
    Atomics.store(control, 0, (head + 1) | 0)
    Atomics.notify(control, 0)
  }

  worker.onmessage = ({ data }) => {
    if (data.type === 'open') {
      canvas.width = data.width
      canvas.height = data.height
      document.title = data.title
      canvas.focus()
    } else if (data.type === 'put') {
      context.putImageData(new ImageData(new Uint8ClampedArray(data.pixels.buffer), data.w, data.h), data.x, data.y)
    } else if (data.type === 'copy') {
      navigator.clipboard?.writeText(data.text).catch(() => {})
    } else if (data.type === 'log') log(data.descriptor, data.line)
    else if (data.type === 'exit') exited(data.status)
  }

  const at = event => ({ x: Math.floor(event.offsetX), y: Math.floor(event.offsetY) })
  canvas.addEventListener('pointerdown', event => {
    if (event.button !== 0 && event.button !== 2) return
    canvas.focus()
    // the right button is one event, as in the other windows
    if (event.button === 2) return push(8, at(event))
    canvas.setPointerCapture(event.pointerId)
    push(0, at(event))
  })
  canvas.addEventListener('contextmenu', event => event.preventDefault())
  canvas.addEventListener('pointerup', event => { if (event.button === 0) push(1, at(event)) })
  canvas.addEventListener('pointermove', event => push(2, at(event)))
  canvas.addEventListener('wheel', event => {
    event.preventDefault()
    if (event.deltaY === 0) return
    push(3, { ...at(event), rows: Math.sign(event.deltaY) * Math.max(1, Math.round(Math.abs(event.deltaY) / 100)) })
  }, { passive: false })
  const held = event => (event.ctrlKey || event.metaKey ? 1 : 0) + (event.altKey ? 2 : 0) + (event.shiftKey ? 4 : 0)
  canvas.addEventListener('keydown', event => {
    if (['Shift', 'Control', 'Alt', 'Meta', 'CapsLock', 'Dead', 'Process'].includes(event.key)) return
    const chord = (event.ctrlKey || event.metaKey) && !event.altKey
    // Ctrl+V is left to the browser, whose paste event brings the text
    if (chord && event.key.toLowerCase() === 'v') return
    event.preventDefault()
    const single = [...event.key].length === 1
    const name = names[event.key] ?? (single ? event.key.toLowerCase() : event.key)
    push(4, { held: held(event), name, text: single && !chord ? event.key : '' })
  })
  canvas.addEventListener('paste', event => {
    event.preventDefault()
    const text = encoder.encode(event.clipboardData.getData('text/plain')).subarray(0, layout.pastedRoom)
    pasted.set(text)
    Atomics.store(control, 2, text.length)
    push(4, { held: 1, name: 'v' })
  })
  canvas.addEventListener('blur', () => push(5))

  const module = await (await fetch(url)).arrayBuffer()
  worker.postMessage({ module, shared, layout, env }, [module])
  return { close: () => push(7) }
}
