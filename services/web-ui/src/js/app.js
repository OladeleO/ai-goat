// ---- Render scenario cards ----
function difficultyBadge(d) {
  const map = { Beginner: "badge-green", Intermediate: "badge-yellow", Advanced: "badge-red" };
  return `<span class="badge ${map[d] || 'badge-blue'}">${d}</span>`;
}

function tagBadge(tag) {
  const map = { aisecops: "badge-red", mlops: "badge-blue", beginner: "badge-green", intermediate: "badge-yellow", advanced: "badge-red" };
  return `<span class="badge ${map[tag] || 'badge-blue'}">${tag}</span>`;
}

function renderScenarios(filter = "all") {
  const grid = document.getElementById("scenario-grid");
  grid.innerHTML = "";

  SCENARIOS.forEach((s) => {
    const visible = filter === "all" || s.tags.includes(filter);
    const card = document.createElement("div");
    card.className = "scenario-card" + (visible ? "" : " hidden");
    card.dataset.tags = s.tags.join(",");

    card.innerHTML = `
      <div class="scenario-header">
        <span class="scenario-num">#${s.id}</span>
        <span class="scenario-title">${s.title}</span>
      </div>
      <p class="scenario-desc">${s.description}</p>
      <div class="scenario-tags">
        ${difficultyBadge(s.difficulty)}
        ${s.owasp ? `<span class="badge badge-blue">OWASP ${s.owasp}</span>` : ""}
        ${s.tags.filter(t => !["beginner","intermediate","advanced"].includes(t)).map(tagBadge).join("")}
      </div>
      <div class="scenario-footer">
        <a class="scenario-link" href="${s.url}">Start →</a>
        <span class="difficulty">${s.difficulty}</span>
      </div>
    `;

    grid.appendChild(card);
  });
}

// ---- Filter buttons ----
document.querySelectorAll(".filter-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    renderScenarios(btn.dataset.filter);
  });
});

// Initial render
renderScenarios("all");
