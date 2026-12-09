const $ = (id) => document.getElementById(id);

const state = { templates: [], clients: [] };

function showMessage(text, isError = false) {
  const el = $("message");
  el.textContent = text;
  el.className =
    "rounded px-3 py-2 text-sm " +
    (isError ? "bg-red-100 text-red-800" : "bg-green-100 text-green-800");
}

async function api(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    let detail = response.statusText;
    try {
      detail = (await response.json()).detail || detail;
    } catch (_) {}
    throw new Error(detail);
  }
  return response.json();
}

function fillSelect(select, items, placeholder) {
  select.replaceChildren(new Option(placeholder, ""));
  for (const item of items) select.add(new Option(item.name, item.id));
}

async function loadTemplates() {
  state.templates = await api("/api/templates");
  fillSelect($("template-select"), state.templates, "— выберите шаблон —");
}

async function loadClients() {
  state.clients = await api("/api/clients");
  fillSelect($("client-select"), state.clients, "— без клиента —");
}

async function loadDocuments() {
  const documents = await api("/api/documents");
  const body = $("documents-body");
  body.replaceChildren();
  for (const doc of documents) {
    const row = body.insertRow();
    row.className = "border-t";
    for (const value of [doc.download_name, doc.template_name, doc.client_name, doc.created_at]) {
      const cell = row.insertCell();
      cell.className = "py-1.5 pr-2";
      cell.textContent = value ?? "—";
    }
    const link = document.createElement("a");
    link.href = `/api/documents/${doc.id}/download`;
    link.textContent = "Скачать";
    link.className = "text-blue-700 underline";
    row.insertCell().append(link);
  }
}

function selectedTemplate() {
  const id = Number($("template-select").value);
  return state.templates.find((t) => t.id === id);
}

function renderFields() {
  const template = selectedTemplate();
  const form = $("fields-form");
  form.replaceChildren();
  $("fields-empty").classList.toggle("hidden", Boolean(template));
  $("generate-btn").disabled = !template;
  $("delete-template-btn").disabled = !template;
  $("delete-template-btn").title = template ? "" : "Сначала выберите шаблон";
  hideDeleteConfirm();
  if (!template) return;

  for (const field of template.fields) {
    const label = document.createElement("label");
    label.className = "text-sm space-y-1";
    const caption = document.createElement("span");
    caption.textContent = field;
    caption.className = "block text-slate-600";
    const input = document.createElement("input");
    input.name = field;
    input.className = "border rounded px-2 py-1.5 w-full";
    label.append(caption, input);
    form.append(label);
  }
  applyClient();
}

// Подставляет реквизиты клиента в поля с совпадающим именем:
// "inn" или "client_inn" -> client.inn
function applyClient() {
  const id = Number($("client-select").value);
  const client = state.clients.find((c) => c.id === id);
  if (!client) return;
  for (const input of $("fields-form").elements) {
    const key = input.name.replace(/^client_/, "");
    if (key in client && key !== "id" && key !== "created_at") {
      input.value = client[key];
    }
  }
}

$("upload-btn").addEventListener("click", async () => {
  const file = $("template-file").files[0];
  if (!file) return showMessage("Выберите .docx файл", true);
  const data = new FormData();
  data.append("file", file);
  try {
    const template = await api("/api/templates", { method: "POST", body: data });
    await loadTemplates();
    $("template-select").value = template.id;
    renderFields();
    showMessage(`Шаблон «${template.name}» загружен, полей: ${template.fields.length}`);
  } catch (error) {
    showMessage(error.message, true);
  }
});

$("template-select").addEventListener("change", renderFields);

function hideDeleteConfirm() {
  $("delete-confirm").hidden = true;
}

$("delete-template-btn").addEventListener("click", () => {
  const template = selectedTemplate();
  if (!template) return;
  $("delete-confirm-text").textContent =
    `Удалить шаблон «${template.name}»? Созданные документы останутся.`;
  $("delete-confirm").hidden = false;
});

$("delete-confirm-no").addEventListener("click", hideDeleteConfirm);

$("delete-confirm-yes").addEventListener("click", async () => {
  const template = selectedTemplate();
  hideDeleteConfirm();
  if (!template) return;
  try {
    await api(`/api/templates/${template.id}`, { method: "DELETE" });
    await loadTemplates();
    renderFields();
    await loadDocuments();
    showMessage(`Шаблон «${template.name}» удалён`);
  } catch (error) {
    showMessage(error.message, true);
  }
});
$("client-select").addEventListener("change", applyClient);

$("client-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(event.target));
  try {
    const client = await api("/api/clients", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    event.target.reset();
    await loadClients();
    $("client-select").value = client.id;
    applyClient();
    showMessage(`Клиент «${client.name}» сохранён`);
  } catch (error) {
    showMessage(error.message, true);
  }
});

$("generate-btn").addEventListener("click", async () => {
  const template = selectedTemplate();
  if (!template) return;
  const values = Object.fromEntries(new FormData($("fields-form")));
  const clientId = $("client-select").value;
  try {
    const doc = await api("/api/documents", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        template_id: template.id,
        client_id: clientId ? Number(clientId) : null,
        values,
      }),
    });
    await loadDocuments();
    showMessage(`Документ создан: ${doc.download_name}`);
    window.location.href = `/api/documents/${doc.id}/download`;
  } catch (error) {
    showMessage(error.message, true);
  }
});

(async () => {
  try {
    await Promise.all([loadTemplates(), loadClients(), loadDocuments()]);
  } catch (error) {
    showMessage(error.message, true);
  }
})();
