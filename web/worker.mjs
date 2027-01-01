// Runs the module of a Yonder program: its window is the page's canvas, its events come through shared memory, which
// is what lets the program wait for them inside its loop.
import { run } from './yerux.mjs'

const decoder = new TextDecoder()

self.onmessage = async ({ data }) => {
  const { module, shared, layout, env } = data
  const control = new Int32Array(shared, 0, layout.control)
  const records = new Int32Array(shared, layout.recordsAt, layout.slots * layout.fields)
  const texts = new Uint8Array(shared, layout.textsAt, layout.slots * layout.textRoom)
  const pasted = new Uint8Array(shared, layout.pastedAt, layout.pastedRoom)
  const lines = ['', '', '']
  const output = (descriptor, bytes) => {
    lines[descriptor] += decoder.decode(bytes)
    const parts = lines[descriptor].split('\n')
    lines[descriptor] = parts.pop()
    for (const line of parts) self.postMessage({ type: 'log', descriptor, line })
  }
  const extern = api => ({
    yonder_web_open: (width, height, title, length) => self.postMessage({
      type: 'open', width: Number(width), height: Number(height), title: decoder.decode(api.bytes(title, length).slice()) }),
    yonder_web_wait: timeout => {
      const tail = Atomics.load(control, 1)
      if (Atomics.load(control, 0) === tail) {
        Atomics.wait(control, 0, tail, timeout < 0n ? Infinity : Number(timeout))
      }
      return BigInt((Atomics.load(control, 0) - tail) | 0)
    },
    yonder_web_next: (record, text, room) => {
      const tail = Atomics.load(control, 1)
      const slot = (tail >>> 0) % layout.slots
      const words = api.bytes(record, 8 * 7)
      const into = new DataView(words.buffer, words.byteOffset, words.byteLength)
      for (let i = 0; i < 7; i++) into.setBigInt64(8 * i, BigInt(records[slot * layout.fields + i]), true)
      const length = records[slot * layout.fields + 5] + records[slot * layout.fields + 6]
      api.bytes(text, Math.min(length, Number(room))).set(texts.subarray(slot * layout.textRoom, slot * layout.textRoom + length))
      Atomics.store(control, 1, (tail + 1) | 0)
    },
    yonder_web_put: (at, x, y, w, h) => {
      const pixels = api.bytes(at, Number(w) * Number(h) * 4).slice()
      self.postMessage({ type: 'put', pixels, x: Number(x), y: Number(y), w: Number(w), h: Number(h) }, [pixels.buffer])
    },
    yonder_web_pasted: (into, room) => {
      const length = Math.min(Atomics.load(control, 2), Number(room))
      api.bytes(into, length).set(pasted.subarray(0, length))
      return BigInt(length)
    },
    yonder_web_copy: (at, length) => self.postMessage({ type: 'copy', text: decoder.decode(api.bytes(at, length).slice()) }),
  })
  const sleep = milliseconds => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, milliseconds)
  try {
    const status = await run(module, { output, extern, env, sleep })
    self.postMessage({ type: 'exit', status })
  } catch (error) {
    self.postMessage({ type: 'log', descriptor: 2, line: String(error.stack ?? error) })
    self.postMessage({ type: 'exit', status: 70 })
  }
}
