const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

const PRODUCTS = CATALOG.flatMap((c) => c.items.map(([name, price, unit, brand, strength, pack, use], n) =>
  ({ name, price, unit, brand, strength, pack, use, n, id: slug(name), cat: c })));
const byCat = (id) => PRODUCTS.filter((p) => p.cat.id === id);
const find = (name) => PRODUCTS.find((p) => p.name === name);
const catUrl = (c) => `products.html?category=${c.id}`;
const prodUrl = (p) => `product.html?id=${p.id}`;

/* ---------- Product images ---------- */
const imgSrc = (p) => PHOTOS[p.id] || `assets/products/${p.id}.svg`;
const pic = (p) => `<img src="${imgSrc(p)}" alt="${esc(p.name)}" loading="lazy">`;
// Each category is represented by the image of its first product.
const catPic = (c) => pic(byCat(c.id)[0]);
const money = (p) => `<span class="price">₹ ${p.price.toLocaleString("en-IN")}<small>/${p.unit}</small></span>`;
const specs = (p) => `<ul class="specs"><li><b>Brand:</b> ${p.brand}</li><li><b>Strength:</b> ${p.strength}</li><li><b>Pack Size:</b> ${p.pack}</li></ul>`;
const quoteBtn = (name, label = "Get Quote", cls = "") => `<button type="button" class="btn ${cls}" data-quote="${esc(name)}">${label}</button>`;
const detailsTable = (p) => `<table><tr><th>Brand</th><td>${p.brand}</td></tr><tr><th>Strength</th><td>${p.strength}</td></tr>
  <tr><th>Pack Size</th><td>${p.pack}</td></tr><tr><th>Unit</th><td>${p.unit}</td></tr>
  <tr><th>Category</th><td><a class="more" href="${catUrl(p.cat)}">${p.cat.name}</a></td></tr></table>`;

const card = (p) => `<article class="card">
  <a class="card-img" href="${prodUrl(p)}" aria-label="${esc(p.name)}">${pic(p)}</a>
  <h4><a href="${prodUrl(p)}">${p.name}</a></h4>${money(p)}${specs(p)}${quoteBtn(p.name)}
</article>`;
const grid = (list) => `<div class="grid">${list.map(card).join("")}</div>`;

/* ---------- Shared layout ---------- */
const logo = () => COMPANY.logo
  ? `<img class="logo-box" src="${COMPANY.logo}" alt="${COMPANY.name} logo">`
  : "";
const waLink = () => `https://wa.me/${COMPANY.phone.replace(/[^0-9]/g, "")}`;
const telLink = () => `tel:${COMPANY.phone.replace(/[^+0-9]/g, "")}`;
const headerCtas = () => `${COMPANY.phone ? `<a class="call-btn" href="${telLink()}">📞 Call ${COMPANY.phone}</a>` : ""}
  <button type="button" class="btn" data-quote="">✉ Send Email</button>`;

function enquiryForm(k) {
  return `<form class="enquiry">
    <label for="${k}-req">Describe Your Requirement</label>
    <textarea id="${k}-req" name="requirement" rows="4" placeholder="Product, strength, quantity..." required></textarea>
    <label for="${k}-country">Country</label>
    <input id="${k}-country" name="country" autocomplete="country-name" placeholder="Destination country" required>
    <label for="${k}-mob">Phone / WhatsApp</label>
    <input id="${k}-mob" name="mobile" type="tel" autocomplete="tel" pattern="\\+?[0-9 \\-]{7,20}" title="Phone number with country code" placeholder="+ country code and number" required>
    <label for="${k}-email">Email</label>
    <input id="${k}-email" name="email" type="email" placeholder="Enter your email">
    <label for="${k}-name">Name</label>
    <input id="${k}-name" name="fullname" placeholder="Enter your name" required>
    <button class="btn">Submit</button>
    <p class="form-note" role="status"></p>
  </form>`;
}

function renderLayout(page) {
  const mega = CATALOG.map((c) => `<div><a href="${catUrl(c)}"><h4>${c.name}</h4></a><ul>${
    byCat(c.id).slice(0, 4).map((p) => `<li><a href="${prodUrl(p)}">${p.name}</a></li>`).join("")
  }</ul><a class="more" href="${catUrl(c)}">View All Products</a></div>`).join("");
  const on = (p) => (p === page || (p === "products" && page === "product") ? "active" : "");

  $("#header").innerHTML = `
  <div class="topbar"><div class="container"><span>Pharmaceutical sourcing &amp; export partner in India</span>
    <span><a href="mailto:${COMPANY.email}">✉ ${COMPANY.email}</a><a href="faq.html">Help &amp; FAQs</a></span></div></div>
  <div class="head-top container">
    <a class="brand" href="index.html">${logo()}<span>
      <span class="meta">${COMPANY.city ? `<span>📍 ${COMPANY.city}</span>` : ""}${COMPANY.gst ? `<span>✔ GST No. - <b>${COMPANY.gst}</b></span>` : ""}<span>🌐 ${COMPANY.website}</span></span>
    </span></a>
    <div class="head-ctas">${headerCtas()}</div>
  </div>`;

  $("#nav").innerHTML = `<div class="container nav-row">
    <button type="button" class="menu-btn" aria-label="Open menu" aria-expanded="false">☰</button>
    <ul class="menu">
      <li><a class="${on("home")}" href="index.html">Home</a></li>
      <li class="has-drop"><a class="${on("products")}" href="products.html">Our Products ▾</a>
        <div class="mega"><div class="container"><div class="mega-grid">${mega}</div>
        <a class="btn block" href="products.html">View All Categories</a></div></div></li>
      <li class="has-drop rel"><a class="${on("about")}" href="about.html">About Us ▾</a>
        <div class="drop"><a href="about.html">Company Profile</a><a href="about.html#process">How We Work</a><a href="about.html#quality">Why Work With Us</a></div></li>
      <li><a class="${on("faq")}" href="faq.html">FAQs</a></li>
      <li><a class="${on("contact")}" href="contact.html">Contact Us</a></li>
    </ul>
    <form class="search" action="products.html" role="search">
      <input name="q" list="suggest" placeholder="Search Products/Services" aria-label="Search products" autocomplete="off" required>
      <datalist id="suggest">${PRODUCTS.map((p) => `<option value="${esc(p.name)}">`).join("")}</datalist>
      <button class="btn">Search</button>
    </form>
    <div class="sticky-ctas">${headerCtas()}</div>
  </div>`;

  const links = (list) => `<ul>${list.map((c) => `<li><a href="${catUrl(c)}">${c.name}</a></li>`).join("")}</ul>`;

  // The contact page has its own form, so it skips the contact band.
  if (page === "contact") $("#contact-band").remove();
  else $("#contact-band").innerHTML = `<div class="container contact-grid">
    <div><h2>Contact Us</h2>
      <div class="info"><i>🏢</i><p><strong>${COMPANY.name}</strong>${COMPANY.contactPerson ? `<br>${COMPANY.contactPerson}` : ""}${COMPANY.address ? `<br>${COMPANY.address}<br>
        <a href="https://maps.google.com/?q=${encodeURIComponent(COMPANY.address)}" target="_blank" rel="noopener">Get Directions →</a>` : ""}</p></div>
      <div class="info"><i>✉</i><p><a href="mailto:${COMPANY.email}">${COMPANY.email}</a></p></div>
      ${COMPANY.phone ? `<div class="info"><i>📞</i><p><a href="${telLink()}">${COMPANY.phone}</a><br><a href="${waLink()}" target="_blank" rel="noopener">Chat on WhatsApp →</a></p></div>` : ""}
    </div>
    <div class="form-box">${enquiryForm("band")}</div>
  </div>`;

  const half = Math.ceil(CATALOG.length / 2);
  $("#footer").innerHTML = `<div class="container foot-grid">
    <div><h3>Company</h3><ul><li><a href="index.html">Home</a></li><li><a href="about.html">About Us</a></li><li><a href="about.html#process">How We Work</a></li><li><a href="about.html#quality">Why Work With Us</a></li><li><a href="faq.html">FAQs</a></li><li><a href="contact.html">Contact Us</a></li><li><a href="credits.html">Image Credits</a></li></ul></div>
    <div><h3><a href="products.html">Our Products</a></h3><div class="two">${links(CATALOG.slice(0, half))}${links(CATALOG.slice(half))}</div></div>
    <div><h3>Reach Us</h3><ul>${[COMPANY.city, COMPANY.phone].filter(Boolean).map((v) => `<li>${v}</li>`).join("")}<li><a href="mailto:${COMPANY.email}">${COMPANY.email}</a></li><li>${COMPANY.website}</li></ul></div>
  </div>
  <div class="legal"><div class="container">© ${new Date().getFullYear()} <strong>${COMPANY.name}</strong>. All Rights Reserved.<br>
    Product listings, prices and images are samples for illustration. Prescription medicines are supplied only against a valid prescription.</div></div>`;

  document.body.insertAdjacentHTML("beforeend", `
    <dialog id="quote"><button type="button" class="close" aria-label="Close">×</button>
      <h3 id="quote-title"></h3>${enquiryForm("modal")}</dialog>
    <button type="button" id="top-btn" aria-label="Back to top">↑</button>`);
}

/* ---------- Pages ---------- */
const profileBoxes = () => PROFILE.map(([icon, label, value]) =>
  `<div class="point"><i>${icon}</i><div><small>${label}</small><strong>${value}</strong></div></div>`).join("");
const faqList = (list) => list.map(([q, a]) => `<details class="faq"><summary>${q}</summary><p>${a}</p></details>`).join("");
const categoryCard = (c) => `<article class="card"><a class="card-img" href="${catUrl(c)}" aria-label="${esc(c.name)}">${catPic(c)}</a>
  <h4><a href="${catUrl(c)}">${c.name}</a></h4><p class="muted">${c.about}</p>
  <ul class="specs">${byCat(c.id).slice(0, 3).map((p) => `<li><a href="${prodUrl(p)}">› ${p.name}</a></li>`).join("")}</ul>
  <a class="btn" href="${catUrl(c)}">View All ${byCat(c.id).length}</a></article>`;

function renderHome() {
  $("#cat-row").innerHTML = CATALOG.map((c) =>
    `<a class="cat" href="${catUrl(c)}"><span>${catPic(c)}</span>${c.name}</a>`).join("");

  const big = [find("Insulin Glargine Prefilled Pen"), find("Digital Blood Pressure Monitor")];
  $("#banner").innerHTML = big.map((p) => `<article class="feature">
      <a class="card-img" href="${prodUrl(p)}" aria-label="${esc(p.name)}">${pic(p)}</a>
      <div><h3><a href="${prodUrl(p)}">${p.name}</a></h3>${money(p)}${specs(p)}${quoteBtn(p.name)}</div></article>`).join("") +
    `<a class="promo" href="products.html">${pic(find("Digital Thermometer"))}<span>View Complete<br>Range of products →</span></a>`;

  $("#highlights").innerHTML = ["Paracetamol 650 mg Tablets", "Multivitamin Softgel Capsules", "Imatinib 400 mg Tablets", "SPF 50 Sunscreen Gel", "Salbutamol 100 mcg Inhaler",
    "Telmisartan 40 mg Tablets", "Oral Rehydration Salts", "Vitamin D3 60000 IU Capsules", "Latanoprost Eye Drops", "Nitrile Examination Gloves"]
    .map((n) => card(find(n))).join("");

  $("#stats").innerHTML = [["No", "Minimum Order Quantity"], ["1 Day", "Quote Response"],
    [CATALOG.length, "Product Categories"], ["1", "Point of Contact"]]
    .map(([n, l]) => `<div><strong>${n}</strong><span>${l}</span></div>`).join("");

  // The profile panel appears once there are at least three real details to show.
  if (PROFILE.length < 3) {
    $("#profile").parentElement.style.gridTemplateColumns = "minmax(0, 1fr)";
    $("#profile").remove();
  } else $("#profile").innerHTML = profileBoxes();
  $("#sections").innerHTML = CATALOG.map((c) => `<div class="cat-block">
      <div class="sub-head"><h3><a href="${catUrl(c)}">${c.name}</a></h3><a href="${catUrl(c)}">View All ›</a></div>
      ${grid(byCat(c.id).slice(0, 5))}</div>`).join("");

  $("#home-faq").innerHTML = faqList(FAQS.slice(0, 4));
}

const sidebar = (current) => `<div class="side"><aside><h3>Our Products</h3>${CATALOG.map((c) =>
  `<a class="${c === current ? "active" : ""}" href="${catUrl(c)}">${c.name}<small>${byCat(c.id).length}</small></a>`).join("")}</aside>
  <div class="help"><h4>Need a bulk price?</h4><p>Send us your list and quantities.</p>${quoteBtn("", "Send Enquiry")}</div></div>`;

const detail = (p) => `<article class="detail">
  <div class="detail-media"><h2><a href="${prodUrl(p)}">${p.name}</a></h2>
    <a class="main-img" href="${prodUrl(p)}" aria-label="${esc(p.name)}">${pic(p)}</a>
    ${quoteBtn(p.name, "Get Best Quote", "outline")}</div>
  <div class="detail-info">
    <div class="approx">Approx. Price: ${money(p)} ${quoteBtn(p.name, "Get Latest Price", "small outline")}</div>
    <h4>Product Details:</h4>
    ${detailsTable(p)}
    <p>${p.use} <a class="more" href="${prodUrl(p)}">View full details</a></p>
    <div class="actions">${quoteBtn(p.name, "Yes! I am Interested")}${quoteBtn(p.name, "Request Callback", "dark")}</div>
  </div></article>`;

function setHeading(title, intro, trail) {
  document.title = `${title} | ${COMPANY.name}`;
  $("#crumbs").innerHTML = [`<a href="index.html">Home</a>`, `<a href="products.html">Our Products</a>`, ...trail].join(" » ");
  $("#page-title").textContent = title;
  $("#intro").textContent = intro;
}

function renderProducts() {
  const params = new URLSearchParams(location.search);
  const q = (params.get("q") || "").trim();
  const cat = q ? undefined : CATALOG.find((c) => c.id === params.get("category"));
  let body;

  if (q) {
    const hits = PRODUCTS.filter((p) => `${p.name} ${p.cat.name} ${p.use}`.toLowerCase().includes(q.toLowerCase()));
    setHeading(`Search results for "${q}"`, `${hits.length} product(s) found.`, []);
    body = hits.length ? grid(hits) : `<p>No match found. ${quoteBtn(q, "Send an enquiry")}</p>`;
  } else if (cat) {
    setHeading(cat.name, `${cat.about} ${byCat(cat.id).length} products with indicative prices.`, [cat.name]);
    body = byCat(cat.id).map(detail).join("");
  } else {
    setHeading("Our Products", `${PRODUCTS.length} products in ${CATALOG.length} categories.`, []);
    body = `<div class="grid">${CATALOG.map(categoryCard).join("")}</div>
      <h2 class="block-title">All Products</h2>${grid(PRODUCTS)}`;
  }
  $("#listing").innerHTML = `${sidebar(cat)}<div>${body}</div>`;
}

function renderProduct() {
  const id = new URLSearchParams(location.search).get("id");
  const p = PRODUCTS.find((x) => x.id === id);
  if (!p) {
    setHeading("Product not found", "This product is not in the catalogue.", []);
    $("#listing").innerHTML = `${sidebar()}<div><a class="btn" href="products.html">Browse all products</a></div>`;
    return;
  }
  const list = byCat(p.cat.id);
  const prev = list[(p.n + list.length - 1) % list.length];
  const next = list[(p.n + 1) % list.length];
  setHeading(p.name, p.use, [`<a href="${catUrl(p.cat)}">${p.cat.name}</a>`, p.name]);
  $("#listing").innerHTML = `${sidebar(p.cat)}<div>
    <article class="detail">
      <div class="detail-media"><div class="main-img">${pic(p)}</div><small class="muted">Image for representation only</small>${quoteBtn(p.name, "Get Best Quote", "outline")}</div>
      <div class="detail-info">
        <div class="approx">Approx. Price: ${money(p)} ${quoteBtn(p.name, "Get Latest Price", "small outline")}</div>
        <h4>Product Details:</h4>${detailsTable(p)}
        <div class="actions">${quoteBtn(p.name, "Yes! I am Interested")}${quoteBtn(p.name, "Request Callback", "dark")}</div>
      </div>
    </article>
    <div class="box info-box">
      <h3>Description</h3><p>${p.name} (${p.strength}, pack size ${p.pack}). ${p.use}</p>
      <h3>Storage</h3><p>${p.cat.storage}</p>
      <h3>Important</h3><p>This is general information, not medical advice. Use medicines and devices only as directed by a doctor or the product label.</p>
    </div>
    <div class="pager"><a href="${prodUrl(prev)}">‹ ${prev.name}</a><a href="${prodUrl(next)}">${next.name} ›</a></div>
    <h2 class="block-title">More in ${p.cat.name}</h2>${grid(list.filter((x) => x !== p).slice(0, 4))}
  </div>`;
}

/* ---------- Behaviour ---------- */
function setup() {
  const dialog = $("#quote");
  document.addEventListener("click", (e) => {
    const trigger = e.target.closest("[data-quote]");
    if (!trigger) return;
    const name = trigger.dataset.quote;
    const form = dialog.querySelector("form");
    form.reset();
    form.querySelector(".form-note").textContent = "";
    form.elements.requirement.value = name ? `I would like a quote for ${name}.` : "";
    $("#quote-title").textContent = name || "Tell Us What You Are Looking For";
    dialog.showModal();
  });
  dialog.querySelector(".close").addEventListener("click", () => dialog.close());

  $$("form.enquiry").forEach((f) => f.addEventListener("submit", (e) => {
    e.preventDefault(); // Frontend only: nothing is sent.
    f.querySelector(".form-note").textContent = `This form is not connected yet, so nothing was sent. Please email ${COMPANY.email}.`;
  }));

  $(".menu-btn").addEventListener("click", (e) => {
    e.currentTarget.setAttribute("aria-expanded", $(".menu").classList.toggle("open"));
  });

  const nav = $("#nav"), top = $("#top-btn");
  const onScroll = () => {
    nav.classList.toggle("stuck", scrollY > 0 && nav.getBoundingClientRect().top <= 0);
    top.classList.toggle("show", scrollY > 500);
  };
  addEventListener("scroll", onScroll, { passive: true });
  top.addEventListener("click", () => scrollTo({ top: 0, behavior: "smooth" }));
}

const page = document.body.dataset.page;
renderLayout(page);
$$("[data-company]").forEach((el) => (el.textContent = COMPANY[el.dataset.company]));
// Hide any paragraph whose company detail has not been filled in.
$$("[data-company]").forEach((el) => { if (!el.textContent) el.closest("p").hidden = true; });
if ($("#profile-table")) $("#profile-table").innerHTML = PROFILE.map(([, l, v]) => `<tr><th>${l}</th><td>${v}</td></tr>`).join("");
if ($("#page-form")) $("#page-form").innerHTML = enquiryForm("page");
if ($("#all-faq")) $("#all-faq").innerHTML = faqList(FAQS);
if ($("#cat-links")) $("#cat-links").innerHTML = CATALOG.map((c) => `<a href="${catUrl(c)}">${c.name}</a>`).join("");
if (page === "home") renderHome();
if (page === "products") renderProducts();
if (page === "product") renderProduct();
setup();
// On phones the category list is a sideways row, so bring the current category into view.
const activeCat = $(".side aside a.active");
if (activeCat) activeCat.parentElement.scrollLeft = activeCat.offsetLeft - activeCat.parentElement.offsetLeft - 12;
// Sections are filled in after load, so jump to a linked #section ourselves.
if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
