// Only a shortcut. GitHub account confirmation is handled by the admin page.
(() => {
  const key = 'zblog:logo:1'
  if (window[key]) return
  window[key] = true
  const home = '/3yearsZhuang/'
  let hits = []
  try {
    hits = JSON.parse(sessionStorage.getItem(key) || '[]')
  } catch {
    // In a restricted browser the counter still works on one page.
  }
  const remember = () => {
    try {
      if (hits.length) sessionStorage.setItem(key, JSON.stringify(hits))
      else sessionStorage.removeItem(key)
    } catch {}
  }
  document.addEventListener('click', (event) => {
    const link = event.target.closest?.('a.navbar-logo, a.hybrid-nav-brand')
    if (!link || link.origin !== location.origin || link.pathname !== home ||
        event.button || event.ctrlKey || event.altKey || event.shiftKey || event.metaKey) {
      hits = []
      remember()
      return
    }
    const now = Date.now()
    if (!Array.isArray(hits) || hits.length > 5 || !hits.every(Number.isFinite) ||
        now < hits.at(-1) || now - hits.at(-1) > 1500 || now - hits[0] > 5500) hits = []
    hits.push(now)
    if (hits.length === 6) {
      event.preventDefault()
      event.stopImmediatePropagation()
      hits = []
      remember()
      location.assign(home + 'admin/')
      return
    }
    remember()
    if (location.pathname === home && !location.search && !location.hash || hits.length > 1) {
      event.preventDefault()
      event.stopImmediatePropagation()
      if (hits.length === 1) window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  }, true)
})()
