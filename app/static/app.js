const productsBody = document.querySelector("#products");
const searchInput = document.querySelector("#search");
const categoryFilter = document.querySelector("#category-filter");
const productDialog = document.querySelector("#product-dialog");
const productForm = document.querySelector("#product-form");
const formError = document.querySelector("#form-error");
const notice = document.querySelector("#notice");
const state = { products: [] };

const categoryLabels = {
  phone: "Phone",
  laptop: "Laptop",
  tablet: "Tablet",
  accessories: "Accessories",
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
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  if (response.status === 204) return null;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof body.detail === "string" ? body.detail : "Request failed.";
    throw new Error(message);
  }
  return body;
}

async function loadProducts() {
  notice.hidden = true;
  try {
    state.products = await request("/api/products?limit=500");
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
  document.querySelector("#warrenty-months").value = product?.warrenty_months ?? 12;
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
      await request(`/api/products/${product.id}`, { method: "DELETE" });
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
    warrenty_months: Number(document.querySelector("#warrenty-months").value),
    description: document.querySelector("#description").value.trim(),
    specs,
    is_active: document.querySelector("#is-active").checked,
  };
  const button = document.querySelector("#save-product");
  button.disabled = true;
  try {
    await request(id ? `/api/products/${id}` : "/api/products", {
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
