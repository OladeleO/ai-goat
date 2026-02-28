// Shared sidebar navigation — injected into every docs page
function renderSidebar(activePage) {
  const nav = [
    {
      title: "Getting Started",
      links: [
        { label: "Introduction",      href: "../getting-started.html",  id: "getting-started" },
        { label: "Setup Guide",       href: "../setup.html",            id: "setup" },
        { label: "Key Concepts",      href: "../concepts.html",         id: "concepts" },
      ],
    },
    {
      title: "AIsecOps Scenarios",
      links: [
        { label: "01 · Prompt Injection",          href: "01-prompt-injection.html",  id: "01" },
        { label: "02 · Insecure Output Handling",  href: "02-insecure-output.html",   id: "02" },
        { label: "03 · Model Poisoning",           href: "03-model-poisoning.html",   id: "03" },
        { label: "04 · API Key Exposure",          href: "04-api-key-exposure.html",  id: "04" },
      ],
    },
    {
      title: "MLOps Scenarios",
      links: [
        { label: "05 · Pipeline Poisoning",        href: "05-mlops-pipeline.html",    id: "05" },
      ],
    },
    {
      title: "Reference",
      links: [
        { label: "OWASP LLM Top 10",  href: "https://owasp.org/www-project-top-10-for-large-language-model-applications/", id: "owasp" },
        { label: "MITRE ATLAS",       href: "https://atlas.mitre.org/",               id: "atlas" },
      ],
    },
  ];

  const sidebar = document.getElementById("docs-sidebar");
  if (!sidebar) return;

  nav.forEach(section => {
    const sec = document.createElement("div");
    sec.className = "sidebar-section";
    sec.innerHTML = `<div class="sidebar-section-title">${section.title}</div>`;

    section.links.forEach(link => {
      const a = document.createElement("a");
      a.href = link.href;
      a.className = "sidebar-link" + (link.id === activePage ? " active" : "");
      if (link.href.startsWith("http")) a.target = "_blank";
      a.innerHTML = link.label;
      sec.appendChild(a);
    });

    sidebar.appendChild(sec);
  });
}
