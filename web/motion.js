// Small moments of movement that CSS alone cannot do. The rest is in motion.css.
// Nothing here runs for people who ask their device for less motion.

const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const colours = ['#d5f484', '#8fc79a', '#275e43', '#f2d98c', '#b9d8e8'];

// A few soft dots drift away from `element`, with an optional note such as "+10 XP" rising above it.
export function celebrate(element, note = '') {
  if (!element || calm()) return;
  const box = element.getBoundingClientRect();
  const layer = document.createElement('div');
  layer.className = 'celebration';
  layer.setAttribute('aria-hidden', 'true');
  // On something wide, stay at its right end, clear of the text.
  layer.style.left = `${box.width > 200 ? box.right - 70 : box.left + box.width / 2}px`;
  layer.style.top = `${box.top + box.height / 2}px`;
  document.body.append(layer);
  const total = 16;
  for (let index = 0; index < total; index++) {
    const dot = document.createElement('i');
    dot.style.background = colours[index % colours.length];
    layer.append(dot);
    const angle = index / total * 2 * Math.PI;
    const reach = 46 + Math.random() * 44;
    const x = Math.cos(angle) * reach;
    const y = Math.sin(angle) * reach;
    dot.animate([
      { transform: 'translate(0, 0) scale(.4)', opacity: 0 },
      { transform: `translate(${x * .7}px, ${y * .7}px) scale(1)`, opacity: 1, offset: .35 },
      { transform: `translate(${x}px, ${y + 26}px) scale(.5)`, opacity: 0 },
    ], { duration: 1100 + Math.random() * 400, easing: 'cubic-bezier(.2, .7, .3, 1)', fill: 'both' });
  }
  if (note) {
    const label = document.createElement('b');
    label.textContent = note;
    layer.append(label);
    label.animate([
      { transform: 'translate(-50%, 4px)', opacity: 0 },
      { transform: 'translate(-50%, -26px)', opacity: 1, offset: .3 },
      { transform: 'translate(-50%, -34px)', opacity: 1, offset: .7 },
      { transform: 'translate(-50%, -50px)', opacity: 0 },
    ], { duration: 1700, easing: 'ease-out', fill: 'both' });
  }
  setTimeout(() => layer.remove(), 1800);
}

// Runs `change`, which reorders the items of `list`, and lets each one glide to its new place.
export function glide(list, change) {
  const before = new Map([...list.children].map(item => [item, item.getBoundingClientRect().top]));
  change();
  if (calm()) return;
  for (const [item, top] of before) {
    const distance = top - item.getBoundingClientRect().top;
    if (distance) item.animate([{ transform: `translateY(${distance}px)` }, { transform: 'none' }], { duration: 220, easing: 'ease-out' });
  }
}
