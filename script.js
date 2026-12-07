/*
 * Controla quando cada card entra em cena e a interação (toque e mouse).
 * As animações em si estão no styles.css; as camadas são geradas por
 * o script layers.py da skill cards-animados.
 */
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const canHover = matchMedia('(hover: hover) and (pointer: fine)').matches;
const cards = [...document.querySelectorAll('.card')];
const startedAt = performance.now();

// só anima depois que as camadas do card terminaram de carregar
const ready = (card) =>
  Promise.all([...card.querySelectorAll('img')].map((img) => img.decode().catch(() => {})));

function enter(card, order) {
  // na abertura, espera o cabeçalho; ao rolar a página, entra logo
  const intro = performance.now() - startedAt < 1200 ? 0.4 : 0;
  card.style.setProperty('--base', `${intro + order * 0.16}s`);
  card.classList.add('is-in');
}

const observer = new IntersectionObserver((entries) => {
  entries
    .filter((entry) => entry.isIntersecting)
    .forEach((entry, order) => {
      observer.unobserve(entry.target);
      ready(entry.target).then(() => enter(entry.target, order));
    });
}, { threshold: 0.35 });

function addRipple(frame, event) {
  const box = frame.getBoundingClientRect();
  // clique via teclado não tem posição: a onda sai do centro
  const fromKeyboard = event.detail === 0;
  const ripple = document.createElement('span');
  ripple.className = 'ripple';
  ripple.style.left = fromKeyboard ? '50%' : `${event.clientX - box.left}px`;
  ripple.style.top = fromKeyboard ? '50%' : `${event.clientY - box.top}px`;
  ripple.addEventListener('animationend', () => ripple.remove());
  frame.append(ripple);
}

// inclina o card e desloca as camadas conforme a posição do mouse
function enableTilt(card) {
  const vars = ['--rx', '--ry', '--px', '--py'];
  card.addEventListener('pointermove', (event) => {
    const box = card.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    const values = [`${(y * -10).toFixed(2)}deg`, `${(x * 7).toFixed(2)}deg`,
                    (x * 2).toFixed(3), (y * 2).toFixed(3)];
    vars.forEach((name, i) => card.style.setProperty(name, values[i]));
  });
  card.addEventListener('pointerleave', () => {
    vars.forEach((name) => card.style.removeProperty(name));
  });
}

cards.forEach((card, index) => {
  card.closest('.cards__item').style.setProperty('--i', index);
  if (reduceMotion) return;

  observer.observe(card);
  card.addEventListener('click', (event) => addRipple(card.querySelector('.card__frame'), event));
  if (canHover) enableTilt(card);
});

document.getElementById('year').textContent = new Date().getFullYear();
