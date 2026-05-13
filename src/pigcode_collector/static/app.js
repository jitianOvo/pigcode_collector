const state = {
  selectedSource: "all",
  searchTerm: "",
  payload: null,
  loading: false,
};

const dom = {
  sourceList: document.getElementById("sourceList"),
  searchInput: document.getElementById("searchInput"),
  loadCachedBtn: document.getElementById("loadCachedBtn"),
  refreshBtn: document.getElementById("refreshBtn"),
  sectionsContainer: document.getElementById("sectionsContainer"),
  loadingState: document.getElementById("loadingState"),
  updatedAt: document.getElementById("updatedAt"),
  boardTitle: document.getElementById("boardTitle"),
  modeLabel: document.getElementById("modeLabel"),
  modeHint: document.getElementById("modeHint"),
  errorBox: document.getElementById("errorBox"),
  sourceCount: document.getElementById("sourceCount"),
  successCount: document.getElementById("successCount"),
  itemCount: document.getElementById("itemCount"),
  sectionCount: document.getElementById("sectionCount"),
};

function init() {
  bindEvents();
  renderActiveSource();
  renderSkeleton();
  loadDashboard({ refresh: false });
}

function bindEvents() {
  dom.sourceList.addEventListener("click", (event) => {
    const button = event.target.closest("[data-source]");
    if (!button || state.loading) {
      return;
    }
    const nextSource = button.dataset.source;
    if (state.selectedSource === nextSource) {
      return;
    }
    state.selectedSource = nextSource;
    renderActiveSource();
    loadDashboard({ refresh: false });
  });

  dom.searchInput.addEventListener("input", (event) => {
    state.searchTerm = event.target.value.trim().toLowerCase();
    renderBoard();
  });

  dom.loadCachedBtn.addEventListener("click", () => {
    loadDashboard({ refresh: false });
  });

  dom.refreshBtn.addEventListener("click", () => {
    loadDashboard({ refresh: true });
  });
}

async function loadDashboard({ refresh }) {
  setLoading(true, refresh ? "正在强制刷新" : "正在读取内容");
  hideError();

  const url = new URL("/api/dashboard", window.location.origin);
  url.searchParams.set("source", state.selectedSource);
  if (refresh) {
    url.searchParams.set("refresh", "true");
  }

  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`请求失败：${response.status}`);
    }
    state.payload = await response.json();
    renderActiveSource();
    renderBoard();
  } catch (error) {
    showError(error.message || "加载失败");
  } finally {
    setLoading(false, "内容已就绪");
  }
}

function renderActiveSource() {
  const buttons = dom.sourceList.querySelectorAll("[data-source]");
  buttons.forEach((button) => {
    button.classList.toggle("is-active", button.dataset.source === state.selectedSource);
  });

  if (state.selectedSource === "all") {
    dom.boardTitle.textContent = "全站内容流";
    dom.modeLabel.textContent = "全站聚合";
    dom.modeHint.textContent = "适合快速扫一遍今天各站在聊什么";
    return;
  }

  const current = (window.__PIGCODE_SOURCES__ || []).find(
    (source) => source.source_id === state.selectedSource,
  );
  dom.boardTitle.textContent = `${current ? current.source_name : state.selectedSource} 内容流`;
  dom.modeLabel.textContent = current ? current.source_name : state.selectedSource;
  dom.modeHint.textContent = "聚焦单站内容，更适合精读和校验结构";
}

function renderBoard() {
  if (!state.payload) {
    renderSkeleton();
    return;
  }

  const filteredResults = filterResults(state.payload.results, state.searchTerm);
  const summary = summarize(filteredResults);

  dom.updatedAt.textContent = formatTimestamp(state.payload.generated_at);
  dom.sourceCount.textContent = String(summary.sourceCount);
  dom.successCount.textContent = String(summary.successCount);
  dom.itemCount.textContent = String(summary.itemCount);
  dom.sectionCount.textContent = String(summary.sectionCount);

  if (!filteredResults.length) {
    dom.sectionsContainer.innerHTML = `
      <div class="empty-state">
        <strong>当前过滤条件下没有匹配内容</strong>
        <p>可以清空关键词，或者切换到其他站点继续看。</p>
      </div>
    `;
    return;
  }

  dom.sectionsContainer.innerHTML = filteredResults.map(renderSourceBoard).join("");
  applyStagger();
}

function renderSourceBoard(result) {
  const statusClass = result.success ? "good" : "bad";
  const statusText = result.success ? "抓取成功" : `抓取失败${result.error ? `: ${escapeHtml(result.error)}` : ""}`;
  const sectionsHtml = result.sections.length
    ? result.sections.map(renderSectionCard).join("")
    : `
        <div class="empty-state">
          <strong>没有可展示的栏目内容</strong>
          <p>${result.error ? escapeHtml(result.error) : "这次抓取没有返回有效条目。"}</p>
        </div>
      `;

  return `
    <article class="source-board">
      <div class="source-head">
        <div>
          <h3 class="source-title">${escapeHtml(result.source_name)}</h3>
        </div>
        <div class="source-meta">
          <span class="meta-tag ${statusClass}">${statusText}</span>
          <span class="meta-tag">${result.item_count} 条内容</span>
          <span class="meta-tag">${result.section_count} 个栏目</span>
          <span class="meta-tag">${formatTimestamp(result.fetched_at)}</span>
        </div>
      </div>
      <div class="section-grid">
        ${sectionsHtml}
      </div>
    </article>
  `;
}

function renderSectionCard(section) {
  const itemsHtml = section.items.length
    ? section.items.map((item) => renderItemCard(item, section.name)).join("")
    : `
        <div class="empty-state">
          <strong>当前栏目暂无内容</strong>
          <p>可能是过滤后为空，或者站点本次没有返回数据。</p>
        </div>
      `;

  return `
    <section class="section-card">
      <h3>${escapeHtml(section.name)}</h3>
      <div class="item-list">
        ${itemsHtml}
      </div>
    </section>
  `;
}

function renderItemCard(item, sectionName) {
  return `
    <article class="item-card">
      <a href="${escapeAttribute(item.url)}" target="_blank" rel="noreferrer">
        ${escapeHtml(item.title)}
      </a>
      <div class="item-meta">
        <span>${escapeHtml(sectionName)}</span>
        <span>${escapeHtml(item.date || "日期未知")}</span>
      </div>
    </article>
  `;
}

function renderSkeleton() {
  dom.sectionsContainer.innerHTML = `
    <div class="skeleton-grid">
      ${Array.from({ length: 6 }, () => '<div class="skeleton-card"></div>').join("")}
    </div>
  `;
}

function setLoading(loading, label) {
  state.loading = loading;
  dom.loadCachedBtn.disabled = loading;
  dom.refreshBtn.disabled = loading;
  dom.loadingState.textContent = label;
  dom.loadingState.classList.toggle("loading", loading);
  dom.loadingState.classList.remove("error");
}

function showError(message) {
  dom.loadingState.textContent = "加载失败";
  dom.loadingState.classList.remove("loading");
  dom.loadingState.classList.add("error");
  dom.errorBox.textContent = message;
  dom.errorBox.classList.remove("hidden");
}

function hideError() {
  dom.errorBox.textContent = "";
  dom.errorBox.classList.add("hidden");
}

function filterResults(results, searchTerm) {
  return results
    .map((result) => {
      const sections = result.sections
        .map((section) => {
          const items = section.items.filter((item) => {
            if (!searchTerm) {
              return true;
            }
            return item.title.toLowerCase().includes(searchTerm);
          });
          return { ...section, items };
        })
        .filter((section) => section.items.length > 0);

      if (!searchTerm) {
        return result;
      }

      return {
        ...result,
        sections,
        item_count: sections.reduce((sum, section) => sum + section.items.length, 0),
        section_count: sections.length,
      };
    })
    .filter((result) => {
      if (!searchTerm) {
        return true;
      }
      return result.sections.length > 0;
    });
}

function summarize(results) {
  return results.reduce(
    (summary, result) => {
      summary.sourceCount += 1;
      summary.successCount += result.success ? 1 : 0;
      summary.itemCount += result.item_count;
      summary.sectionCount += result.section_count;
      return summary;
    },
    {
      sourceCount: 0,
      successCount: 0,
      itemCount: 0,
      sectionCount: 0,
    },
  );
}

function formatTimestamp(value) {
  if (!value) {
    return "时间未知";
  }
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function pad(value) {
  return String(value).padStart(2, "0");
}

function applyStagger() {
  document.querySelectorAll(".section-card").forEach((card, index) => {
    card.style.animationDelay = `${Math.min(index * 60, 360)}ms`;
  });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function escapeAttribute(value) {
  return escapeHtml(value);
}

init();
