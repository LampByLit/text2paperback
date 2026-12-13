const form = document.getElementById("form");
const fileInput = document.getElementById("file");
const textInput = document.getElementById("text");
const fileLabel = document.getElementById("file-label");
const dropzone = document.getElementById("dropzone");
const submitBtn = document.getElementById("submit");
const errorEl = document.getElementById("error");
const statusEl = document.getElementById("status");
const tabs = document.querySelectorAll(".tab");
const panels = {
  upload: document.getElementById("panel-upload"),
  paste: document.getElementById("panel-paste"),
};

let activeTab = "upload";

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    activeTab = tab.dataset.tab;
    tabs.forEach((t) => t.classList.toggle("active", t === tab));
    Object.entries(panels).forEach(([key, el]) => {
      el.classList.toggle("active", key === activeTab);
    });
  });
});

fileInput.addEventListener("change", () => {
  const f = fileInput.files?.[0];
  fileLabel.textContent = f ? f.name : "Choose a .txt file or drag it here";
});

["dragenter", "dragover"].forEach((ev) => {
  dropzone.addEventListener(ev, (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
});
["dragleave", "drop"].forEach((ev) => {
  dropzone.addEventListener(ev, (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
  });
});
dropzone.addEventListener("drop", (e) => {
  const f = e.dataTransfer?.files?.[0];
  if (f && (f.type === "text/plain" || f.name.endsWith(".txt"))) {
    fileInput.files = e.dataTransfer.files;
    fileLabel.textContent = f.name;
    tabs.forEach((t) => t.classList.toggle("active", t.dataset.tab === "upload"));
    activeTab = "upload";
    Object.entries(panels).forEach(([key, el]) => {
      el.classList.toggle("active", key === "upload");
    });
  }
});

textInput.addEventListener("input", () => {
  textInput.style.height = "auto";
  textInput.style.height = `${Math.min(textInput.scrollHeight, window.innerHeight * 0.6)}px`;
});

function showError(msg) {
  errorEl.hidden = !msg;
  errorEl.textContent = msg || "";
  statusEl.hidden = true;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");

  const body = new FormData();
  if (activeTab === "upload") {
    const f = fileInput.files?.[0];
    if (!f) {
      showError("Choose a .txt file first.");
      return;
    }
    body.append("file", f);
  } else {
    const t = textInput.value.trim();
    if (!t) {
      showError("Paste some text first.");
      return;
    }
    body.append("text", t);
  }

  submitBtn.disabled = true;
  statusEl.hidden = false;
  statusEl.textContent = "Converting…";

  try {
    const res = await fetch("/api/convert", { method: "POST", body });
    if (!res.ok) {
      let msg = `Request failed (${res.status})`;
      try {
        const j = await res.json();
        if (j.detail) msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
      } catch {
        /* ignore */
      }
      showError(msg);
      return;
    }
    const blob = await res.blob();
    const disp = res.headers.get("Content-Disposition") || "";
    const match = /filename="([^"]+)"/i.exec(disp);
    const name = match?.[1] || "text2paperback.zip";
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
    URL.revokeObjectURL(url);
    statusEl.textContent = "Download started.";
  } catch {
    showError("Network error. Try again.");
  } finally {
    submitBtn.disabled = false;
  }
});