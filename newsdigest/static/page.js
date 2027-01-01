const send = (path, link) =>
  fetch(path, {
    method: 'POST',
    headers: { 'X-Requested-With': 'fetch' },
    body: new URLSearchParams({ link }),
  })

// A story is read once it is opened, also with the middle button.
function opened(event) {
  const article = event.target.closest('h2 a') && event.target.closest('article')
  if (!article || event.button > 1) return
  article.classList.add('read')
  send('/read', article.querySelector('h2 a').href)
}
document.addEventListener('click', opened)
document.addEventListener('auxclick', opened)

document.addEventListener('submit', async (event) => {
  if (!event.target.matches('.save')) return
  event.preventDefault()
  const button = event.target.querySelector('button')
  const saved = button.getAttribute('aria-pressed') === 'true'
  const answer = await send('/save', event.target.elements.link.value).catch(() => null)
  if (!answer?.ok) return event.target.submit()
  button.setAttribute('aria-pressed', String(!saved))
  const count = document.querySelector('nav a:last-of-type span')
  count.textContent = Number(count.textContent) + (saved ? -1 : 1)
})
