"use strict";

const $ = id => document.getElementById(id);
const money = cents => new Intl.NumberFormat("en-IE", {
  style: "currency", currency: "EUR"
}).format(cents / 100);
let dishes = [];
let cart = new Map();
let busy = false;

// API data is inserted as text, never interpreted as HTML.
function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}
function message(text, error = false) {
  $("message").textContent = text;
  $("message").className = error ? "error" : "";
}
async function api(path, body) {
  const response = await fetch(`/api${path}`, body === undefined ? {} : {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  });
  let data;
  try { data = await response.json(); }
  catch { throw new Error(`The backend returned a non-JSON response (${response.status}).`); }
  if (!response.ok) throw new Error(data.error?.message || `HTTP ${response.status}`);
  return data;
}
// Serialize UI actions so a slow response cannot overwrite a newer selection.
async function action(work) {
  if (busy) return;
  busy = true;
  document.querySelectorAll("button, select, input").forEach(n => { n.disabled = true; });
  try { await work(); }
  catch (error) { message(error.message, true); }
  finally {
    busy = false;
    document.querySelectorAll("button, select, input").forEach(n => { n.disabled = false; });
    renderCart();
    document.querySelectorAll("[data-unavailable]").forEach(n => { n.disabled = true; });
    const ready = Boolean($("user").value && $("restaurant").value);
    ["refresh-menu", "refresh-user"].forEach(id => { $(id).disabled = !ready; });
    $("user").disabled = !$("user").options.length;
    $("restaurant").disabled = !$("restaurant").options.length;
  }
}
function button(text, handler) {
  const node = element("button", text);
  node.addEventListener("click", () => action(handler));
  return node;
}
function identities(id, records) {
  $(id).replaceChildren(...records.map(record => {
    const option = element("option", record.name);
    option.value = record.id;
    return option;
  }));
}
function renderCart() {
  const rows = [];
  let total = 0;
  for (const [id, item] of cart) {
    total += item.price_cents * item.quantity;
    const row = element("div", undefined, "row");
    const quantity = element("input");
    quantity.type = "number"; quantity.min = "1"; quantity.max = "99";
    quantity.value = item.quantity;
    quantity.setAttribute("aria-label", `Quantity of ${item.name}`);
    quantity.disabled = busy;
    quantity.addEventListener("change", () => {
      const value = Number(quantity.value);
      if (!Number.isInteger(value) || value < 1 || value > 99) {
        quantity.value = item.quantity; message("Quantity must be between 1 and 99.", true); return;
      }
      item.quantity = value; renderCart();
    });
    const remove = button("Remove", async () => { cart.delete(id); });
    remove.disabled = busy;
    row.append(element("span", item.name, "name"), quantity,
      element("span", money(item.price_cents * item.quantity)), remove);
    rows.push(row);
  }
  $("cart").replaceChildren(...(rows.length ? rows : [element("p", "Your cart is empty.", "empty")]));
  $("total").textContent = `Indicative total: ${money(total)}`;
  $("submit").disabled = busy || !cart.size || !$("user").value || !$("restaurant").value;
}
function renderMenu() {
  $("menu").replaceChildren(...(dishes.length ? dishes.map(dish => {
    const row = element("div", undefined, "row");
    const add = button("Add", async () => {
      const existing = cart.get(dish.id);
      if (existing?.quantity === 99) throw new Error("Maximum quantity is 99.");
      if (existing) existing.quantity++;
      else cart.set(dish.id, {...dish, quantity: 1});
      message("Added to cart.");
    });
    if (!dish.available) { add.dataset.unavailable = "true"; add.disabled = true; }
    row.append(element("span", dish.name, "name"), element("span", money(dish.price_cents)),
      element("span", dish.available ? "Available" : "Unavailable"), add);
    return row;
  }) : [element("p", "No dishes available.", "empty")]));
}
async function loadMenu() {
  dishes = await api(`/restaurants/${$("restaurant").value}/menu`);
  renderMenu();
  // Existing cart prices remain indicative; only the backend confirms prices.
}
function renderOrders(id, orders) {
  $(id).replaceChildren(...(orders.length ? orders.map(order => {
    const box = element("article", undefined, "order");
    box.append(element("strong", `Order #${order.id} — ${money(order.total_cents)}`),
      element("p", `User ${order.user_id} · Restaurant ${order.restaurant_id}`),
      element("p", order.created_at));
    order.items.forEach(item => box.append(element("p",
      `${item.quantity} × ${item.name} at ${money(item.unit_price_cents)}`)));
    return box;
  }) : [element("p", "No recorded orders.", "empty")]));
}
async function loadUserOrders() {
  renderOrders("user-orders", await api(`/orders?user_id=${$("user").value}`));
}
$("user").addEventListener("change", () => action(async () => {
  cart.clear(); await loadUserOrders(); message("User changed; cart cleared.");
}));
$("restaurant").addEventListener("change", () => action(async () => {
  cart.clear(); await loadMenu();
  message("Restaurant changed; cart cleared.");
}));
$("refresh-menu").addEventListener("click", () => action(loadMenu));
$("refresh-user").addEventListener("click", () => action(loadUserOrders));
$("submit").addEventListener("click", () => action(async () => {
  const result = await api("/orders", {
    user_id: Number($("user").value), restaurant_id: Number($("restaurant").value),
    items: [...cart].map(([dish_id, item]) => ({dish_id, quantity: item.quantity}))
  });
  // Clear only after success. A failed submission retains all cart lines.
  cart.clear();
  message(`Order #${result.order_id} acknowledged. Refreshing recorded orders…`);
  await loadUserOrders();
  message(`Order #${result.order_id} acknowledged. Check the recorded orders to verify storage.`);
}));
action(async () => {
  identities("user", await api("/users"));
  identities("restaurant", await api("/restaurants"));
  if (!$("user").value || !$("restaurant").value) throw new Error("The backend must provide at least one user and restaurant.");
  await loadMenu(); await loadUserOrders();
  message("Ready. Select a user and restaurant to begin.");
});
