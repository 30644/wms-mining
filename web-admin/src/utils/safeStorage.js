// 安全 localStorage 封装 — 防止 Chrome LevelDB 损坏导致页面崩溃
const safeStorage = {
  get(key) {
    try { return localStorage.getItem(key) } catch (e) { return null }
  },
  getJSON(key) {
    try {
      const raw = localStorage.getItem(key)
      return raw ? JSON.parse(raw) : null
    } catch (e) { return null }
  },
  set(key, val) {
    try { localStorage.setItem(key, val) } catch (e) {}
  },
  setJSON(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)) } catch (e) {}
  },
  remove(key) {
    try { localStorage.removeItem(key) } catch (e) {}
  },
  clear() {
    try { localStorage.clear() } catch (e) {}
  }
}

export default safeStorage
