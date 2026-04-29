/* ============================================
   QuestRAG — Frontend Application Logic
   ============================================ */

const API_BASE = "";

// ---- State ----
let isLoading = false;
const uploadedDocs = [];

// ---- DOM refs ----
const messagesArea    = document.getElementById("messagesArea");
const questionInput   = document.getElementById("questionInput");
const sendBtn         = document.getElementById("sendBtn");
const charCount       = document.getElementById("charCount");
const statusIndicator = document.getElementById("statusIndicator");
const statusText      = statusIndicator.querySelector(".status-text");

const dropZone        = document.getElementById("dropZone");
const fileInput       = document.getElementById("fileInput");
const uploadProgress  = document.getElementById("uploadProgress");
const progressFilename = document.getElementById("progressFilename");
const progressFill    = document.getElementById("progressFill");
const progressStatus  = document.getElementById("progressStatus");
const historyList     = document.getElementById("historyList");

// ============================================
//  TAB NAVIGATION
// ============================================
document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("panel" + capitalize(btn.dataset.tab)).classList.add("active");
    });
});

function capitalize(s) {
    return s.charAt(0).toUpperCase() + s.slice(1);
}

// ============================================
//  HEALTH CHECK
// ============================================
async function checkHealth() {
    try {
        const res = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(4000) });
        if (res.ok) {
            statusIndicator.className = "status-indicator online";
            statusText.textContent = "API online";
        } else {
            throw new Error();
        }
    } catch {
        statusIndicator.className = "status-indicator offline";
        statusText.textContent = "API offline";
    }
}

checkHealth();
setInterval(checkHealth, 15000);

// ============================================
//  TEXT INPUT
// ============================================
questionInput.addEventListener("input", () => {
    autoResize(questionInput);
    const len = questionInput.value.trim().length;
    charCount.textContent = `${questionInput.value.length} / 2000`;
    if (len > 0 && !isLoading) {
        sendBtn.classList.add("enabled");
        sendBtn.disabled = false;
    } else {
        sendBtn.classList.remove("enabled");
        sendBtn.disabled = true;
    }
});

questionInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        if (!sendBtn.disabled) sendQuestion();
    }
});

function autoResize(el) {
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 120) + "px";
}

// ============================================
//  EXAMPLE PROMPTS
// ============================================
function fillExample(btn) {
    questionInput.value = btn.textContent;
    questionInput.dispatchEvent(new Event("input"));
    questionInput.focus();
}

// ============================================
//  CHAT — SEND QUESTION
// ============================================
async function sendQuestion() {
    const question = questionInput.value.trim();
    if (!question || isLoading) return;

    // Clear welcome if present
    const welcome = messagesArea.querySelector(".welcome-message");
    if (welcome) welcome.remove();

    // Show user message
    appendMessage("user", question);
    questionInput.value = "";
    questionInput.dispatchEvent(new Event("input"));
    autoResize(questionInput);

    // Show loading
    isLoading = true;
    sendBtn.classList.remove("enabled");
    sendBtn.disabled = true;
    const loadingEl = appendLoading();

    try {
        const res = await fetch(`${API_BASE}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question, max_attempts: 3 }),
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `Erro ${res.status}`);
        }

        const data = await res.json();
        loadingEl.remove();

        appendAssistantMessage(data);
    } catch (err) {
        loadingEl.remove();
        appendMessage("assistant", `⚠️ Erro ao gerar resposta:\n\n${err.message}`);
    } finally {
        isLoading = false;
    }
}

// ============================================
//  CHAT — MESSAGE RENDERING
// ============================================
function appendMessage(role, text) {
    const msg = document.createElement("div");
    msg.className = `message ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = role === "user" ? "EU" : "AI";

    const content = document.createElement("div");
    content.className = "message-content";

    if (role === "assistant") {
        content.innerHTML = renderMarkdown(text);
    } else {
        content.textContent = text;
    }

    msg.appendChild(avatar);
    msg.appendChild(content);
    messagesArea.appendChild(msg);
    scrollToBottom();
    return msg;
}

function appendAssistantMessage(data) {
    const msg = document.createElement("div");
    msg.className = "message assistant";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "AI";

    const content = document.createElement("div");
    content.className = "message-content";
    content.innerHTML = renderMarkdown(data.response || "Sem resposta.");

    // Metadata badges
    const meta = document.createElement("div");
    meta.className = "message-meta";

    if (data.retrieval_attempts != null) {
        meta.appendChild(makeBadge(`🔍 ${data.retrieval_attempts} tentativa(s)`));
    }
    if (data.valid_context != null) {
        meta.appendChild(
            makeBadge(
                data.valid_context ? "✅ Contexto válido" : "❌ Contexto insuficiente",
                data.valid_context ? "success" : "warning"
            )
        );
    }
    if (data.validation_confidence != null) {
        meta.appendChild(makeBadge(`🎯 ${(data.validation_confidence * 100).toFixed(0)}% confiança`));
    }
    if (data.sources && data.sources.length > 0) {
        const uniqueSources = [...new Set(data.sources)];
        uniqueSources.forEach((s) => meta.appendChild(makeBadge(`📄 ${s}`)));
    }

    if (meta.children.length > 0) {
        content.appendChild(meta);
    }

    msg.appendChild(avatar);
    msg.appendChild(content);
    messagesArea.appendChild(msg);
    scrollToBottom();
}

function makeBadge(text, variant = "") {
    const badge = document.createElement("span");
    badge.className = "meta-badge" + (variant ? " " + variant : "");
    badge.textContent = text;
    return badge;
}

function appendLoading() {
    const msg = document.createElement("div");
    msg.className = "message assistant loading-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "AI";

    const content = document.createElement("div");
    content.className = "message-content";
    content.innerHTML = '<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>';

    msg.appendChild(avatar);
    msg.appendChild(content);
    messagesArea.appendChild(msg);
    scrollToBottom();
    return msg;
}

function scrollToBottom() {
    requestAnimationFrame(() => {
        messagesArea.scrollTop = messagesArea.scrollHeight;
    });
}

// ============================================
//  SIMPLE MARKDOWN RENDERER
// ============================================
function renderMarkdown(text) {
    if (!text) return "";

    // Escape HTML
    let html = text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

    // Headers
    html = html.replace(/^### (.+)$/gm, "<h3>$1</h3>");
    html = html.replace(/^## (.+)$/gm, "<h2>$1</h2>");
    html = html.replace(/^# (.+)$/gm, "<h1>$1</h1>");

    // Bold and italic
    html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/\*(.+?)\*/g, "<em>$1</em>");

    // Inline code
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");

    // Horizontal rule
    html = html.replace(/^---$/gm, "<hr>");

    // Unordered lists
    html = html.replace(/^[-*] (.+)$/gm, "<li>$1</li>");

    // Ordered lists
    html = html.replace(/^\d+\.\s(.+)$/gm, "<li>$1</li>");

    // Wrap consecutive <li> in <ul>
    html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, "<ul>$1</ul>");

    // Paragraphs — wrap remaining lines
    html = html
        .split("\n\n")
        .map((block) => {
            block = block.trim();
            if (!block) return "";
            if (/^<[hul]|^<hr|^<ol/i.test(block)) return block;
            return `<p>${block.replace(/\n/g, "<br>")}</p>`;
        })
        .join("");

    return html;
}

// ============================================
//  FILE UPLOAD — DRAG & DROP
// ============================================
dropZone.addEventListener("click", () => fileInput.click());

function handleDragOver(e) {
    e.preventDefault();
    dropZone.classList.add("dragover");
}

function handleDragLeave(e) {
    e.preventDefault();
    dropZone.classList.remove("dragover");
}

function handleDrop(e) {
    e.preventDefault();
    dropZone.classList.remove("dragover");

    const files = e.dataTransfer.files;
    if (files.length > 0) uploadFile(files[0]);
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) uploadFile(files[0]);
    fileInput.value = "";
}

// ============================================
//  FILE UPLOAD — API CALL
// ============================================
async function uploadFile(file) {
    if (!file.name.toLowerCase().endsWith(".pdf")) {
        alert("Apenas arquivos PDF são aceitos.");
        return;
    }

    // Show progress
    uploadProgress.classList.remove("hidden");
    progressFilename.textContent = file.name;
    progressFill.style.width = "0%";
    progressStatus.textContent = "Enviando...";
    progressStatus.className = "progress-status";

    // Animate progress bar
    let fakeProgress = 0;
    const interval = setInterval(() => {
        fakeProgress = Math.min(fakeProgress + Math.random() * 15, 85);
        progressFill.style.width = fakeProgress + "%";
    }, 400);

    try {
        const formData = new FormData();
        formData.append("file", file);

        const res = await fetch(`${API_BASE}/documents/ingest`, {
            method: "POST",
            body: formData,
        });

        clearInterval(interval);

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `Erro ${res.status}`);
        }

        const data = await res.json();

        progressFill.style.width = "100%";
        progressStatus.textContent = `✓ ${data.chunks_count} chunks indexados com sucesso!`;
        progressStatus.className = "progress-status success";

        addHistoryItem(data);
        uploadedDocs.push(data);

        setTimeout(() => {
            uploadProgress.classList.add("hidden");
        }, 3000);
    } catch (err) {
        clearInterval(interval);
        progressFill.style.width = "100%";
        progressFill.style.background = "var(--error)";
        progressStatus.textContent = `✗ ${err.message}`;
        progressStatus.className = "progress-status error";

        setTimeout(() => {
            uploadProgress.classList.add("hidden");
            progressFill.style.background = "";
        }, 5000);
    }
}

function addHistoryItem(data) {
    // Remove empty placeholder
    const empty = historyList.querySelector(".empty-history");
    if (empty) empty.remove();

    const item = document.createElement("div");
    item.className = "history-item";
    item.innerHTML = `
        <div class="history-item-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                <polyline points="14 2 14 8 20 8"/>
            </svg>
        </div>
        <div class="history-item-info">
            <div class="history-item-name">${escapeHtml(data.filename)}</div>
            <div class="history-item-detail">${data.chunks_count} chunks • ${data.document_source}</div>
        </div>
        <span class="history-item-badge">${data.status || "indexed"}</span>
    `;

    historyList.prepend(item);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
