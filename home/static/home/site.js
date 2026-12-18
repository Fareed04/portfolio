const theme = document.querySelector('#theme');

function setTheme(dark) {
    document.documentElement.classList.toggle('dark', dark);
    theme.setAttribute('aria-pressed', String(dark));
}

theme.hidden = false;
setTheme(matchMedia('(prefers-color-scheme: dark)').matches);
theme.addEventListener('click', () => {
    const dark = !document.documentElement.classList.contains('dark');
    setTheme(dark);
    try { localStorage.theme = dark ? 'dark' : 'light'; } catch {}
});
try {
    if (localStorage.theme) setTheme(localStorage.theme === 'dark');
} catch {}

const filters = document.querySelector('#filters');
if (filters) {
    filters.hidden = false;
    const buttons = filters.querySelectorAll('button');
    const cards = document.querySelectorAll('[data-category]');
    for (const button of buttons) {
        button.addEventListener('click', () => {
            const filter = button.dataset.filter;
            for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
            for (const card of cards) card.hidden = Boolean(filter && card.dataset.category !== filter);
        });
    }
}
