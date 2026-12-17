const form = document.getElementById('item-form');
const message = document.getElementById('message');
const itemList = document.getElementById('item-list');

// Small helper that creates an element and sets its text safely
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function setTodayAsDefault() {
  form.last_service.value = new Date().toLocaleDateString('en-CA'); // YYYY-MM-DD
}

async function loadSummary() {
  const res = await fetch('/api/summary');
  const data = await res.json();
  document.getElementById('total').textContent = data.total;
  document.getElementById('overdue').textContent = data.overdue;
  document.getElementById('soon').textContent = data.soon;
  document.getElementById('warranty').textContent = data.warranty;
}

function serviceText(item) {
  const days = item.service_days_left;
  if (days < 0) return 'Service overdue by ' + Math.abs(days) + ' day(s)';
  if (days === 0) return 'Service due today';
  return 'Next service on ' + item.next_service + ' (in ' + days + ' days)';
}

function warrantyText(item) {
  if (item.warranty_status === 'none') return 'No warranty added';
  if (item.warranty_status === 'expired') return 'Warranty expired on ' + item.warranty_end;
  if (item.warranty_status === 'expiring') return 'Warranty ends soon: ' + item.warranty_end;
  return 'Warranty valid until ' + item.warranty_end;
}

function buildCard(item) {
  const card = el('div', 'card ' + item.service_status);
  card.appendChild(el('h3', '', item.name));
  card.appendChild(el('p', 'category', item.category));
  card.appendChild(el('p', '', serviceText(item)));
  card.appendChild(el('p', '', warrantyText(item)));
  if (item.notes) card.appendChild(el('p', '', 'Notes: ' + item.notes));

  const actions = el('div', 'actions');

  const servicedBtn = el('button', '', 'Mark serviced today');
  servicedBtn.addEventListener('click', async function () {
    await fetch('/api/items/' + item.id + '/serviced', { method: 'POST' });
    refresh();
  });

  const deleteBtn = el('button', 'danger', 'Delete');
  deleteBtn.addEventListener('click', async function () {
    if (!confirm('Delete ' + item.name + '?')) return;
    await fetch('/api/items/' + item.id, { method: 'DELETE' });
    refresh();
  });

  actions.appendChild(servicedBtn);
  actions.appendChild(deleteBtn);
  card.appendChild(actions);
  return card;
}

async function loadItems() {
  const res = await fetch('/api/items');
  const items = await res.json();

  itemList.textContent = ''; // clear old cards
  if (items.length === 0) {
    itemList.appendChild(el('p', '', 'No items yet. Add your first one above.'));
    return;
  }
  items.forEach(function (item) {
    itemList.appendChild(buildCard(item));
  });
}

function refresh() {
  loadItems();
  loadSummary();
}

form.addEventListener('submit', async function (event) {
  event.preventDefault(); // stop the page from reloading
  message.textContent = '';

  const data = Object.fromEntries(new FormData(form));
  const res = await fetch('/api/items', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });

  if (!res.ok) {
    const err = await res.json();
    message.textContent = err.error;
    return;
  }

  form.reset();
  setTodayAsDefault();
  refresh();
});

setTodayAsDefault();
refresh();