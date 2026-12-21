const prices = { apple: 3, pear: 2 };
let lines = JSON.parse(localStorage.getItem('basket') ?? '{}');
let previous = null;

function save(next) {
  previous = lines;
  lines = next;
  localStorage.setItem('basket', JSON.stringify(lines));
  draw();
}

function change(name, by) {
  const next = { ...lines, [name]: (lines[name] ?? 0) + by };
  if (next[name] === 0) delete next[name];
  save(next);
}

function draw() {
  const list = document.querySelector('#lines');
  list.replaceChildren(...Object.entries(lines).map(([name, count]) => {
    const item = document.createElement('li');
    const remove = document.createElement('button');
    remove.textContent = 'Remove';
    remove.onclick = () => change(name, -1);
    item.append(`${name} x ${count} `, remove);
    return item;
  }));
  document.querySelector('#total').value = Object.entries(lines)
    .reduce((sum, [name, count]) => sum + prices[name] * count, 0);
}

for (const name of Object.keys(prices)) {
  document.querySelector(`#${name}`).onclick = () => change(name, 1);
}
document.querySelector('#undo').onclick = () => previous && save(previous);
draw();
