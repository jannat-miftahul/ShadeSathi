const productsBody = document.querySelector("#products");
const searchInput = document.querySelector("#search");
const categoryFilter = document.querySelector("#category-filter");
const productDialog = document.querySelector("#product-dialog");
const productForm = document.querySelector("#product-form");
const formError = document.querySelector("#form-error");
const notice = document.querySelector("#notice");
const state = { products: [], token: localStorage.getItem("shadesathi_token"), user: null, messages: [] };

const categoryLabels = {
  lipstick: "Lipstick",
  foundation: "Foundation",
  eye: "Eye",
  blush: "Blush",
  skincare: "Skincare",
};

const money = new Intl.NumberFormat("en-BD", {
  style: "currency",
  currency: "BDT",
  maximumFractionDigits: 2,
});

function makeCell(value, className = "") {
  const cell = document.createElement("td");
  if (className) cell.className = className;
  cell.textContent = value;
  return cell;
}

function filteredProducts() {
  const term = searchInput.value.trim().toLocaleLowerCase();
  const category = categoryFilter.value;
  return state.products.filter((product) => {
    const matchesText = !term || [product.name, product.brand, product.slug]
      .some((value) => value.toLocaleLowerCase().includes(term));
    return matchesText && (!category || product.category === category);
  });
}

function renderProducts() {
  const products = filteredProducts();
  productsBody.replaceChildren();
  document.querySelector("#product-count").textContent = state.products.length;
  document.querySelector("#result-count").textContent =
    `${products.length} product${products.length === 1 ? "" : "s"} shown`;

  if (products.length === 0) {
    const row = document.createElement("tr");
    const cell = makeCell(
      state.products.length ? "No products match your search." : "Your catalog is empty. Add a product to get started.",
      "empty-cell",
    );
    cell.colSpan = 6;
    row.append(cell);
    productsBody.append(row);
    return;
  }

  for (const product of products) {
    const row = document.createElement("tr");
    const nameCell = document.createElement("td");
    const name = document.createElement("span");
    name.className = "product-name";
    name.textContent = product.name;
    const slug = document.createElement("span");
    slug.className = "product-slug";
    slug.textContent = product.slug;
    nameCell.append(name, slug);

    const categoryCell = document.createElement("td");
    const category = document.createElement("span");
    category.className = "category-chip";
    category.textContent = categoryLabels[product.category] || product.category;
    categoryCell.append(category);

    const stockCell = document.createElement("td");
    const stock = document.createElement("span");
    stock.className = product.stock > 0 ? "stock-chip" : "stock-chip out";
    stock.textContent = product.stock > 0 ? `${product.stock} in stock` : "Out of stock";
    stockCell.append(stock);

    const actions = document.createElement("td");
    const actionGroup = document.createElement("div");
    actionGroup.className = "row-actions";
    if (state.user?.role === "admin") {
      for (const [action, label, symbol] of [
        ["edit", `Edit ${product.name}`, "Edit"],
        ["delete", `Delete ${product.name}`, "Delete"],
      ]) {
        const button = document.createElement("button");
        button.className = "icon-button";
        button.type = "button";
        button.dataset.action = action;
        button.dataset.id = product.id;
        button.setAttribute("aria-label", label);
        button.textContent = symbol;
        actionGroup.append(button);
      }
    }
    actions.append(actionGroup);

    row.append(
      nameCell,
      makeCell(product.brand),
      categoryCell,
      makeCell(money.format(Number(product.price)), "price"),
      stockCell,
      actions,
    );
    productsBody.append(row);
  }
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(state.token ? { Authorization: `Bearer ${state.token}` } : {}), ...options.headers },
  });
  if (response.status === 204) return null;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof body.detail === "string"
      ? body.detail
      : Array.isArray(body.detail)
        ? body.detail.map((item) => item.msg).filter(Boolean).join("; ")
        : "Request failed.";
    throw new Error(message);
  }
  return body;
}

async function loadProducts() {
  notice.hidden = true;
  try {
    state.products = await request("/api/v1/products?limit=100");
    renderProducts();
  } catch (error) {
    notice.textContent = `Could not load products: ${error.message}`;
    notice.hidden = false;
    productsBody.replaceChildren();
    const row = document.createElement("tr");
    const cell = makeCell("The catalog could not be loaded.", "empty-cell");
    cell.colSpan = 6;
    row.append(cell);
    productsBody.append(row);
    document.querySelector("#result-count").textContent = "Catalog unavailable";
  }
}

async function checkDatabase() {
  const dot = document.querySelector("#connection-dot");
  const label = document.querySelector("#connection-label");
  try {
    await request("/health/db");
    dot.className = "online";
    label.textContent = "Database connected";
  } catch {
    dot.className = "offline";
    label.textContent = "Database unavailable";
  }
}

function slugify(value) {
  return value.trim().toLocaleLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

function openDialog(product = null) {
  productForm.reset();
  formError.hidden = true;
  document.querySelector("#product-id").value = product?.id || "";
  document.querySelector("#dialog-title").textContent = product ? "Edit product" : "Add a product";
  document.querySelector("#save-product").textContent = product ? "Save changes" : "Save product";
  document.querySelector("#name").value = product?.name || "";
  document.querySelector("#slug").value = product?.slug || "";
  document.querySelector("#slug").dataset.edited = product ? "true" : "";
  document.querySelector("#brand").value = product?.brand || "";
  document.querySelector("#category").value = product?.category || "phone";
  document.querySelector("#price").value = product?.price ?? "";
  document.querySelector("#stock").value = product?.stock ?? 0;
  document.querySelector("#shelf-life-months").value = product?.shelf_life_months ?? 24;
  document.querySelector("#description").value = product?.description || "";
  document.querySelector("#specs").value = JSON.stringify(product?.specs || {}, null, 2);
  document.querySelector("#is-active").checked = product?.is_active ?? true;
  productDialog.showModal();
}

document.querySelector("#add-product").addEventListener("click", () => openDialog());
document.querySelector("#close-dialog").addEventListener("click", () => productDialog.close());
document.querySelector("#cancel-dialog").addEventListener("click", () => productDialog.close());
document.querySelector("#refresh").addEventListener("click", () => {
  loadProducts();
  checkDatabase();
});
searchInput.addEventListener("input", renderProducts);
categoryFilter.addEventListener("change", renderProducts);

document.querySelector("#name").addEventListener("input", (event) => {
  const slug = document.querySelector("#slug");
  if (!slug.dataset.edited) slug.value = slugify(event.target.value);
});
document.querySelector("#slug").addEventListener("input", (event) => {
  event.target.dataset.edited = "true";
});

productsBody.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const product = state.products.find((item) => item.id === button.dataset.id);
  if (!product) return;
  if (button.dataset.action === "edit") {
    openDialog(product);
    return;
  }
  if (button.dataset.action === "delete" && window.confirm(`Delete "${product.name}"?`)) {
    try {
      await request(`/api/v1/products/${product.id}`, { method: "DELETE" });
      await loadProducts();
    } catch (error) {
      notice.textContent = `Could not delete product: ${error.message}`;
      notice.hidden = false;
    }
  }
});

productForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  formError.hidden = true;
  let specs;
  try {
    specs = JSON.parse(document.querySelector("#specs").value || "{}");
    if (!specs || Array.isArray(specs) || typeof specs !== "object") {
      throw new Error("Specifications must be a JSON object.");
    }
  } catch {
    formError.textContent = "Enter valid JSON object specifications.";
    formError.hidden = false;
    return;
  }

  const id = document.querySelector("#product-id").value;
  const payload = {
    name: document.querySelector("#name").value.trim(),
    slug: document.querySelector("#slug").value.trim(),
    brand: document.querySelector("#brand").value.trim(),
    category: document.querySelector("#category").value,
    price: Number(document.querySelector("#price").value),
    stock: Number(document.querySelector("#stock").value),
    shelf_life_months: Number(document.querySelector("#shelf-life-months").value),
    description: document.querySelector("#description").value.trim(),
    specs,
    is_active: document.querySelector("#is-active").checked,
  };
  const button = document.querySelector("#save-product");
  button.disabled = true;
  try {
    await request(id ? `/api/v1/products/${id}` : "/api/v1/products", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    productDialog.close();
    await loadProducts();
  } catch (error) {
    formError.textContent = error.message;
    formError.hidden = false;
  } finally {
    button.disabled = false;
  }
});

loadProducts();
checkDatabase();

function updateAccount() {
  const loggedIn = Boolean(state.user);
  document.querySelector("#account-label").textContent = loggedIn
    ? `${state.user.full_name} · ${state.user.role}`
    : "Sign in to place orders or manage the catalog";
  document.querySelector("#login-form").hidden = loggedIn;
  document.querySelector("#logout").hidden = !loggedIn;
  document.querySelector("#add-product").hidden = state.user?.role !== "admin";
  renderProducts();
}

async function loadOrders() {
  const target = document.querySelector("#orders-list");
  try {
    const orders = await request("/api/v1/orders");
    target.replaceChildren();
    if (!orders.length) { target.textContent = "No orders yet."; return; }
    for (const order of orders) {
      const row = document.createElement("p");
      row.textContent = `${order.id.slice(0, 8)} · ${order.status} · ${money.format(Number(order.total))}`;
      target.append(row);
    }
  } catch (error) { target.textContent = error.message; }
}

async function loadLowStock() {
  const target = document.querySelector("#low-stock-list");
  try {
    const products = await request("/api/v1/admin/low-stock?threshold=5");
    target.replaceChildren();
    if (!products.length) { target.textContent = "No low-stock products."; return; }
    for (const product of products) {
      const row = document.createElement("p");
      row.textContent = `${product.name} · ${product.stock} left`;
      target.append(row);
    }
  } catch (error) { target.textContent = error.message; }
}

document.querySelector("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const result = await request("/api/v1/auth/login", { method: "POST", body: JSON.stringify({
      email: document.querySelector("#login-email").value,
      password: document.querySelector("#login-password").value,
    }) });
    state.token = result.access_token;
    localStorage.setItem("shadesathi_token", state.token);
    state.user = result.user;
    updateAccount();
    await Promise.all([loadOrders(), loadLowStock()]);
  } catch (error) { notice.textContent = error.message; notice.hidden = false; }
});

document.querySelector("#logout").addEventListener("click", () => {
  state.token = null; state.user = null; state.messages = [];
  localStorage.removeItem("shadesathi_token");
  document.querySelector("#orders-list").textContent = "Sign in to view your orders.";
  document.querySelector("#low-stock-list").textContent = "Administrator sign in required.";
  const chatArea = document.querySelector("#chat-messages");
  chatArea.replaceChildren();
  const note = document.createElement("p");
  note.className = "chat-note";
  note.textContent = "Sign in to ask about shades, stock, orders, or shop policies.";
  chatArea.append(note);
  updateAccount();
});
document.querySelector("#load-orders").addEventListener("click", loadOrders);
document.querySelector("#load-low-stock").addEventListener("click", loadLowStock);
document.querySelector("#chat-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const input = document.querySelector("#chat-input");
  const text = input.value.trim();
  if (!text) return;
  const area = document.querySelector("#chat-messages");
  const question = document.createElement("p"); question.className = "chat-user"; question.textContent = text; area.append(question);
  state.messages.push({ role: "user", content: text }); input.value = "";
  try {
    const answer = await request("/api/v1/chat", { method: "POST", body: JSON.stringify({ messages: state.messages }) });
    state.messages.push({ role: "assistant", content: answer.answer });
    const reply = document.createElement("p"); reply.className = "chat-answer"; reply.textContent = answer.answer;
    const trace = document.createElement("small");
    trace.textContent = [...(answer.tools_used || []), ...(answer.sources || [])].join(" · ") || "No tool or document used";
    area.append(reply, trace); area.scrollTop = area.scrollHeight;
  } catch (error) { const reply = document.createElement("p"); reply.textContent = error.message; area.append(reply); }
});

if (state.token) {
  request("/api/v1/auth/me").then((user) => { state.user = user; updateAccount(); loadOrders(); loadLowStock(); })
    .catch(() => { state.token = null; localStorage.removeItem("shadesathi_token"); updateAccount(); });
} else updateAccount();
