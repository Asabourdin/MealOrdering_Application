"use strict";

const $ = id => document.getElementById(id);
const money = cents => new Intl.NumberFormat("en-IE", {
  style: "currency", currency: "EUR"
}).format(cents / 100);
let busy = false;

// Treat API strings as plain text rather than HTML.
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
// Lock the workspace during requests to avoid stale selection responses.
async function action(work) {
  if (busy) return;
  busy = true;
  document.querySelectorAll("button, select, input").forEach(n => { n.disabled = true; });
  try { await work(); }
  catch (error) { message(error.message, true); }
  finally {
    busy = false;
    document.querySelectorAll("button, select, input").forEach(n => { n.disabled = false; });
    const ready = Boolean($("restaurant").value);
    ["refresh-menu", "refresh-orders", "restaurant"].forEach(id => { $(id).disabled = !ready; });
  }
}
// Convert decimal euros to cents without floating-point rounding.
function centsFromInput(value) {
  if (!/^\d+(\.\d{1,2})?$/.test(value)) throw new Error("Enter a nonnegative price with at most two decimal places.");
  const [whole, fraction = ""] = value.split(".");
  const cents = Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
  if (!Number.isSafeInteger(cents)) throw new Error("Price is too large.");
  return cents;
}
async function loadMenu() {
  const dishes = await api(`/restaurants/${$("restaurant").value}/menu`);
  $("management").replaceChildren(...(dishes.length ? dishes.map(dish => {
    const row = element("div", undefined, "row");
    const price = element("input"); price.type = "text"; price.inputMode = "decimal";
    price.value = (dish.price_cents / 100).toFixed(2);
    price.setAttribute("aria-label", `Price in euros for ${dish.name}`);
    const available = element("input"); available.type = "checkbox"; available.checked = dish.available;
    const label = element("label", "Available"); label.append(available);
    const save = element("button", "Save");
    save.addEventListener("click", () => action(async () => {
      await api(`/restaurants/${$("restaurant").value}/menu/${dish.id}`, {
        price_cents: centsFromInput(price.value), available: available.checked
      });
      // Reread actual values instead of assuming that an acknowledgment saved them.
      await loadMenu();
      message("Update acknowledged. The reloaded menu shows the backend's current values.");
    }));
    row.append(element("span", dish.name, "name"), price, element("span", "EUR"), label, save);
    return row;
  }) : [element("p", "No dishes available.", "empty")]));
}
async function loadOrders() {
  const orders = await api(`/restaurants/${$("restaurant").value}/orders`);
  $("restaurant-orders").replaceChildren(...(orders.length ? orders.map(order => {
    const box = element("article", undefined, "order");
    box.append(element("strong", `Order #${order.id} — ${money(order.total_cents)}`),
      element("p", `User ${order.user_id} · ${order.created_at}`));
    order.items.forEach(item => box.append(element("p",
      `${item.quantity} × ${item.name} at ${money(item.unit_price_cents)}`)));
    return box;
  }) : [element("p", "No recorded orders.", "empty")]));
}
$("restaurant").addEventListener("change", () => action(async () => {
  await loadMenu(); await loadOrders(); message("Restaurant changed.");
}));
$("refresh-menu").addEventListener("click", () => action(loadMenu));
$("refresh-orders").addEventListener("click", () => action(loadOrders));
action(async () => {
  const restaurants = await api("/restaurants");
  $("restaurant").replaceChildren(...restaurants.map(restaurant => {
    const option = element("option", restaurant.name); option.value = restaurant.id;
    return option;
  }));
  if (!$("restaurant").value) throw new Error("The backend must provide at least one restaurant.");
  await loadMenu(); await loadOrders(); message("Ready. Select a restaurant to begin.");
});
