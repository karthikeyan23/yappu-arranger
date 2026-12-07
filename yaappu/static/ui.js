/* Shared UI: the ழ் loader, the boot screen and grammar-term popovers. */
(function () {
  "use strict";

  /* ───────── ழ் loader ───────── */
  const SVG_NS = "http://www.w3.org/2000/svg";
  // A ring turns while ழ் is drawn stroke by stroke, then inked in.
  function zhSvg() {
    return '<svg viewBox="0 0 120 120" aria-hidden="true">' +
      '<circle class="track" cx="60" cy="60" r="54"/><circle class="arc" cx="60" cy="60" r="54"/>' +
      '<text class="ink" x="60" y="62">ழ்</text><text class="pen" x="60" y="62">ழ்</text></svg>';
  }
  function loader(label, size) {
    const box = document.createElement("div");
    box.className = "zh-loader";
    box.setAttribute("role", "status");
    if (size) box.style.setProperty("--zh", size);
    box.innerHTML = zhSvg();
    const lbl = document.createElement("span");
    lbl.className = "lbl";
    lbl.textContent = label || "";
    box.append(lbl);
    return box;
  }

  /* ───────── boot screen ───────── */
  // Stays until the Tamil fonts are in, so the page never flashes a fallback face.
  function boot() {
    const el = document.getElementById("boot");
    if (!el) return;
    const holder = el.querySelector("[data-zh]");
    if (holder) holder.innerHTML = zhSvg();
    const started = performance.now();
    let done = false;
    const hide = () => {
      if (done) return;
      done = true;
      const wait = Math.max(0, 550 - (performance.now() - started));
      setTimeout(() => { el.classList.add("gone"); setTimeout(() => el.remove(), 400); }, wait);
    };
    const fonts = document.fonts ? document.fonts.ready : Promise.resolve();
    Promise.all([fonts, new Promise(r => (document.readyState === "complete" ? r() : addEventListener("load", r, { once: true })))]).then(hide);
    setTimeout(hide, 2600);
  }

  /* ───────── glossary ───────── */
  // doc: the chapter on /ilakkanam; kind: the label in the popover's title bar.
  const G = {};
  const add = (term, kind, doc, text, pat) => { G[term] = { kind, doc, text, pat }; };

  add("மாத்திரை", "எழுத்து", "maathirai", "எழுத்தை ஒலிக்கும் கால அளவு. குறில் 1, நெடில் 2, ஒற்று ½ மாத்திரை.");
  add("குறில்", "எழுத்து", "maathirai", "குறுகி ஒலிக்கும் உயிர்: அ இ உ எ ஒ, அவை ஏறிய உயிர்மெய்யும் (க, சி, து). 1 மாத்திரை.");
  add("நெடில்", "எழுத்து", "maathirai", "நீண்டு ஒலிக்கும் உயிர்: ஆ ஈ ஊ ஏ ஐ ஓ ஔ, அவை ஏறிய உயிர்மெய்யும் (கா, சீ, மை). 2 மாத்திரை.");
  add("ஒற்று", "எழுத்து", "maathirai", "மெய் எழுத்து (க், ம், ன்). ½ மாத்திரை. தனியாக அசை ஆகாது; முன் உள்ள எழுத்தோடு சேரும்.");
  add("ஆய்தம்", "எழுத்து", "maathirai", "ஃ என்னும் சார்பெழுத்து. ½ மாத்திரை.");
  add("குற்றியலுகரம்", "சிறப்பு விதி", "special", "சொல் இறுதியில் வல்லினத்தின் மேல் வரும் உகரம் (நாடு, உலகு). ½ மாத்திரையாகக் குறுகி ஒற்றுபோல் முன் அசையை மூடலாம்.");
  add("குற்றியலிகரம்", "சிறப்பு விதி", "maathirai", "யகரம் வரும்போது குறுகும் இகரம் (நாடியாது). ½ மாத்திரை.");
  add("அளபெடை", "சிறப்பு விதி", "special", "ஓசை நிறைக்க நெடிலுக்குப் பின் அதன் இன உயிர் கூடுதலாக வருவது (தொழாஅர்). கூடுதல் உயிர் தனி எழுத்து; 1 மாத்திரை.");

  add("அசை", "அடுக்கு 2", "asai", "சீரின் உறுப்பு. ஒன்று அல்லது இரண்டு உயிர் எழுத்தால் ஆனது; நேர் அல்லது நிரை.");
  add("நேர்", "அசை", "asai", "தனிக்குறில் அல்லது தனிநெடில், ஒற்றுடனோ இன்றியோ: க, கல், கா, கால். குறியீடு 1.", "நேர் = 1");
  add("நிரை", "அசை", "asai", "குறிலில் தொடங்கும் இரண்டு எழுத்து, ஒற்றுடனோ இன்றியோ: மரம், பலா, கடல். நெடில் நிரையைத் தொடங்காது. குறியீடு 0.", "நிரை = 0");

  add("சீர்", "அடுக்கு 3", "seer", "அசைகள் சேர்ந்த அலகு. ஈரசைச் சீர் இயற்சீர்; மூவசைச் சீர் இறுதி அசையைப் பொறுத்து காய் அல்லது கனி.");
  add("இயற்சீர்", "சீர்", "seer", "இரண்டு அசையால் ஆன சீர்: தேமா, புளிமா, கூவிளம், கருவிளம். ஆசிரியப்பாவுக்கு உரியது.");
  add("வெண்சீர்", "சீர்", "seer", "நேரில் முடியும் மூவசைச் சீர் (காய்ச்சீர்): தேமாங்காய் முதலிய நான்கு.");
  add("வஞ்சியுரிச்சீர்", "சீர்", "seer", "நிரையில் முடியும் மூவசைச் சீர் (கனிச்சீர்): தேமாங்கனி முதலிய நான்கு.");
  add("மா", "சீர் வகை", "seer", "நேரில் முடியும் ஈரசைச் சீர்: தேமா, புளிமா.");
  add("விளம்", "சீர் வகை", "seer", "நிரையில் முடியும் ஈரசைச் சீர்: கூவிளம், கருவிளம்.");
  add("காய்", "சீர் வகை", "seer", "நேரில் முடியும் மூவசைச் சீர்: தேமாங்காய், புளிமாங்காய், கூவிளங்காய், கருவிளங்காய்.");
  add("கனி", "சீர் வகை", "seer", "நிரையில் முடியும் மூவசைச் சீர்: தேமாங்கனி, புளிமாங்கனி, கூவிளங்கனி, கருவிளங்கனி. வஞ்சிப்பாவின் அடையாளம்.");
  const K = { 1: "நேர்", 0: "நிரை" };
  const two = { "தேமா": [1, 1], "புளிமா": [0, 1], "கூவிளம்": [1, 0], "கருவிளம்": [0, 0] };
  for (const [name, bits] of Object.entries(two)) {
    const cls = bits[1] ? "மா" : "விளம்";
    add(name, "வாய்பாடு · இயற்சீர்", "seer", `${bits.map(b => K[b]).join(" + ")} என்னும் ஈரசைச் சீர். ${cls} வகை.`, bits.join(" "));
    const stem = name.endsWith("ம்") ? name.slice(0, -2) : name;
    for (const [end, b, kind] of [["ங்காய்", 1, "காய் · வெண்சீர்"], ["ங்கனி", 0, "கனி · வஞ்சியுரிச்சீர்"]]) {
      const full = (name.endsWith("ம்") ? stem : name) + "ங்" + end.slice(2);
      const all = [...bits, b];
      add(full, "வாய்பாடு · மூவசை", "seer", `${all.map(x => K[x]).join(" + ")} என்னும் மூவசைச் சீர். ${kind}.`, all.join(" "));
    }
  }
  add("ஈற்றுச்சீர்", "வெண்பா", "seer", "வெண்பாவின் கடைசிச் சீர். நாள், மலர், காசு, பிறப்பு என்னும் நான்கில் ஒன்றாக வரவேண்டும்.");
  add("நாள்", "ஈற்றுச்சீர்", "seer", "ஒரே நேர் அசையால் ஆன வெண்பா ஈற்றுச்சீர்.", "1");
  add("மலர்", "ஈற்றுச்சீர்", "seer", "ஒரே நிரை அசையால் ஆன வெண்பா ஈற்றுச்சீர்.", "0");
  add("காசு", "ஈற்றுச்சீர்", "seer", "நேர் + நேர்; இறுதி உகரம் பெரும்பாலும் குற்றியலுகரம்.", "1 1");
  add("பிறப்பு", "ஈற்றுச்சீர்", "seer", "நிரை + நேர்; இறுதி உகரம் பெரும்பாலும் குற்றியலுகரம்.", "0 1");

  add("தளை", "அடுக்கு 4", "thalai", "நின்ற சீரின் இறுதியும் வரும் சீரின் முதல் அசையும் சேரும் கட்டு. ஏழு வகை; ஒவ்வொரு பாவுக்கும் உரிய தளை உண்டு.");
  add("நேரொன்றாசிரியத்தளை", "தளை 1", "thalai", "மாச்சீர் முன் நேர் வருவது. ஆசிரியப்பாவின் தளை.", "மா → நேர்");
  add("நிரையொன்றாசிரியத்தளை", "தளை 2", "thalai", "விளச்சீர் முன் நிரை வருவது. ஆசிரியப்பாவின் தளை.", "விளம் → நிரை");
  add("இயற்சீர் வெண்டளை", "தளை 3", "thalai", "மா முன் நிரை, அல்லது விளம் முன் நேர் வருவது. வெண்பாவின் தளை.", "மா → நிரை · விளம் → நேர்");
  add("வெண்சீர் வெண்டளை", "தளை 4", "thalai", "காய்ச்சீர் முன் நேர் வருவது. வெண்பாவின் தளை.", "காய் → நேர்");
  add("வெண்டளை", "தளை", "thalai", "இயற்சீர் வெண்டளை, வெண்சீர் வெண்டளை இரண்டின் பொதுப் பெயர். வெண்பா முழுதும் வெண்டளையால் ஆனது.");
  add("ஆசிரியத்தளை", "தளை", "thalai", "நேரொன்றாசிரியத்தளை, நிரையொன்றாசிரியத்தளை இரண்டின் பொதுப் பெயர்.");
  add("கலித்தளை", "தளை 5", "thalai", "காய்ச்சீர் முன் நிரை வருவது. கலிப்பாவின் தளை.", "காய் → நிரை");
  add("ஒன்றிய வஞ்சித்தளை", "தளை 6", "thalai", "கனிச்சீர் முன் நிரை வருவது. வஞ்சிப்பாவின் தளை.", "கனி → நிரை");
  add("ஒன்றாத வஞ்சித்தளை", "தளை 7", "thalai", "கனிச்சீர் முன் நேர் வருவது. வஞ்சிப்பாவின் தளை.", "கனி → நேர்");
  add("வஞ்சித்தளை", "தளை", "thalai", "ஒன்றிய, ஒன்றாத வஞ்சித்தளை இரண்டின் பொதுப் பெயர்.");

  add("அடி", "அடுக்கு 5", "adi", "பாடலின் ஒரு வரி. அதில் உள்ள சீர்களின் எண்ணிக்கையால் பெயர் பெறும்.");
  add("குறளடி", "அடி", "adi", "இரண்டு சீர் கொண்ட அடி.", "2 சீர்");
  add("சிந்தடி", "அடி", "adi", "மூன்று சீர் கொண்ட அடி. வெண்பாவின் ஈற்றடி இது.", "3 சீர்");
  add("அளவடி", "அடி", "adi", "நான்கு சீர் கொண்ட அடி; நேரடி என்றும் பெயர். பெரும்பாலான பாக்களின் அடிப்படை.", "4 சீர்");
  add("நேரடி", "அடி", "adi", "அளவடியின் மறு பெயர்: நான்கு சீர் கொண்ட அடி.", "4 சீர்");
  add("நெடிலடி", "அடி", "adi", "ஐந்து சீர் கொண்ட அடி.", "5 சீர்");
  add("கழிநெடிலடி", "அடி", "adi", "ஆறு அல்லது அதற்கு மேற்பட்ட சீர் கொண்ட அடி. விருத்தங்களில் வரும்.", "6+ சீர்");
  add("ஈற்றடி", "அடி", "adi", "பாடலின் கடைசி அடி. வெண்பாவில் இது சிந்தடி (மூன்று சீர்).");
  add("ஈற்றயலடி", "அடி", "adi", "கடைசிக்கு முந்தைய அடி. நேரிசை ஆசிரியப்பாவில் இது சிந்தடி.");

  add("தொடை", "அடுக்கு 6", "thodai", "சீர்களிடையேயும் அடிகளிடையேயும் வரும் ஒலி ஒப்புமை: மோனை, எதுகை, இயைபு முதலியன.");
  add("மோனை", "தொடை", "thodai", "சீர்களின் முதல் எழுத்து ஒன்றுதல். இன எழுத்துகளும் (அ ஆ ஐ ஔ, ம வ …) ஒன்றாகக் கொள்ளப்படும்.");
  add("எதுகை", "தொடை", "thodai", "சீர்களின் இரண்டாம் எழுத்து ஒன்றுதல்; முதல் எழுத்தின் குறில்/நெடில் அளவும் ஒன்றவேண்டும்.");
  add("இயைபு", "தொடை", "thodai", "அடிகளின் இறுதி எழுத்தோ சொல்லோ ஒன்றுதல்.");
  add("அந்தாதி", "தொடை", "thodai", "ஓர் அடியின் இறுதிச் சீர், அசை அல்லது எழுத்தே அடுத்த அடியின் தொடக்கமாக வருவது.");
  add("இரட்டை", "தொடை", "thodai", "அடி முழுதும் ஒரே சொல் மீண்டும் மீண்டும் வருவது.");
  add("செந்தொடை", "தொடை", "thodai", "மோனை, எதுகை முதலிய எந்தத் தொடையும் இல்லாத அடி.");
  add("முரண்", "தொடை", "thodai", "எதிர்ச்சொற்கள் ஒன்றுக்கொன்று வருவது (இன்பம் – துன்பம்). பொருள் சார்ந்தது; அளவி கணிப்பதில்லை.");

  add("பா", "அடுக்கு 7", "paa", "செய்யுளின் வகை. வெண்பா, ஆசிரியப்பா, கலிப்பா, வஞ்சிப்பா என நான்கு; ஒவ்வொன்றுக்கும் ஓசை, தளை, அடி விதிகள் உண்டு.");
  add("வெண்பா", "பா", "paa", "செப்பலோசை. வெண்டளை மட்டும்; கனிச்சீர் வராது. அடிக்கு நான்கு சீர், ஈற்றடி மூன்று; ஈற்றுச்சீர் நாள், மலர், காசு, பிறப்பு.");
  add("குறள் வெண்பா", "வெண்பா", "paa", "இரண்டு அடி வெண்பா: 4 + 3 சீர். திருக்குறள் முழுதும் இவ்வடிவம்.", "4 + 3");
  add("சிந்தியல் வெண்பா", "வெண்பா", "paa", "மூன்று அடி வெண்பா.", "4 + 4 + 3");
  add("ஆசிரியப்பா", "பா", "paa", "அகவலோசை. ஆசிரியத்தளை மிகுந்து வரும்; அடிக்கு மூன்று அல்லது நான்கு சீர்; குறைந்தது மூன்று அடி. சங்கப் பாடல்கள் பெரும்பாலும் இவ்வகை.");
  add("கலிப்பா", "பா", "paa", "துள்ளலோசை. கலித்தளை மிகுந்து வரும்; காய்ச்சீர் பெருகும்.");
  add("வஞ்சிப்பா", "பா", "paa", "தூங்கலோசை. வஞ்சித்தளை; கனிச்சீர் மிகும்; இரண்டு அல்லது மூன்று சீர் அடிகள்.");
  add("செப்பலோசை", "ஓசை", "paa", "வெண்பாவின் ஓசை: உரையாடுவது போன்ற சீரான நடை.");
  add("அகவலோசை", "ஓசை", "paa", "ஆசிரியப்பாவின் ஓசை: அழைத்துச் சொல்லும் நீண்ட நடை.");
  add("துள்ளலோசை", "ஓசை", "paa", "கலிப்பாவின் ஓசை: துள்ளி வரும் நடை.");
  add("தூங்கலோசை", "ஓசை", "paa", "வஞ்சிப்பாவின் ஓசை: தாழ்ந்து தொடரும் நடை.");
  add("பாவினம்", "பா", "paavinam", "ஒவ்வொரு பாவுக்கும் தாழிசை, துறை, விருத்தம் என மூன்று இனம்; மொத்தம் பன்னிரண்டு. அடி எண்ணிக்கையாலும் அடிக்குச் சீர் எண்ணிக்கையாலும் அறியப்படும்.");
  add("தாழிசை", "பாவினம்", "paavinam", "பாவினத்தின் ஒரு வகை; பெரும்பாலும் மூன்று அடி, அல்லது ஒத்த பாடல் மூன்று அடுக்கி வருவது.");
  add("துறை", "பாவினம்", "paavinam", "பாவினத்தின் ஒரு வகை; நான்கு அடி, சில இடங்களில் சீர் குறைந்தோ மிகுந்தோ.");
  add("விருத்தம்", "பாவினம்", "paavinam", "பாவினத்தின் ஒரு வகை; நான்கு அடியும் அளவொத்து வருவது. கம்பராமாயணம் விருத்தங்களால் ஆனது.");

  const TERMS = Object.keys(G).sort((a, b) => b.length - a.length);
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // Tamil has no \b: a term must not touch another Tamil letter on either side.
  const RX = new RegExp("(?<![\\u0B80-\\u0BFF])(" + TERMS.map(esc).join("|") + ")(?![\\u0B80-\\u0BFF])", "g");
  const SKIP = "textarea, input, select, option, pre, a, script, style, .term, .pop, .no-gloss, .s-text, .poem-text, .poem, " +
    ".recon-line, .recon-src, .notation, .mcell, .asai, .sec-btn, .stepnav, .seg, .rtabs, .tabs, .btn, .chip-btn, .stepper, .out, .adi-head, .s-no, .s-clock, .stat";

  function attach(root) {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.nodeValue || !/[஀-௿]/.test(n.nodeValue)) return NodeFilter.FILTER_REJECT;
        const p = n.parentElement;
        if (!p || p.closest(SKIP)) return NodeFilter.FILTER_REJECT;
        const btn = p.closest("button");
        if (btn && !btn.closest(".issues")) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    // Mark a term once per card, list item or table row, so the page is not all underlines.
    const seen = new Map();
    const groupOf = n => n.parentElement.closest("li, tr, .check-col, .inam, .thodai-group, .card") || root;
    for (const node of nodes) {
      const group = groupOf(node);
      if (!seen.has(group)) seen.set(group, new Set());
      const done = seen.get(group);
      const text = node.nodeValue;
      RX.lastIndex = 0;
      if (!RX.test(text)) continue;
      RX.lastIndex = 0;
      const frag = document.createDocumentFragment();
      let last = 0, m;
      while ((m = RX.exec(text))) {
        if (done.has(m[1])) continue;
        done.add(m[1]);
        if (m.index > last) frag.append(text.slice(last, m.index));
        const span = document.createElement("span");
        span.className = "term";
        span.tabIndex = 0;
        span.dataset.term = m[1];
        span.textContent = m[1];
        frag.append(span);
        last = m.index + m[1].length;
      }
      if (!last) continue;
      if (last < text.length) frag.append(text.slice(last));
      node.replaceWith(frag);
    }
  }

  /* ───────── popover ───────── */
  const DOCS = "./ilakkanam.html";
  let pop = null, current = null, showT = 0, hideT = 0, pinned = false;
  function ensurePop() {
    if (pop) return pop;
    pop = document.createElement("div");
    pop.className = "pop";
    pop.setAttribute("role", "dialog");
    pop.addEventListener("mouseenter", () => clearTimeout(hideT));
    pop.addEventListener("mouseleave", () => { if (!pinned) hideSoon(); });
    document.body.append(pop);
    return pop;
  }
  function fill(term) {
    const g = G[term];
    const p = ensurePop();
    p.innerHTML = "";
    const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
    const bar = el("div", "bar");
    const dots = el("span", "dots"); dots.append(el("i"), el("i"), el("i"));
    dots.firstChild.title = "மூட";
    dots.firstChild.style.cursor = "pointer";
    dots.firstChild.addEventListener("click", hide);
    bar.append(dots, el("span", "kind", g.kind));
    const body = el("div", "body");
    body.append(el("h4", "", term));
    if (g.pat) body.append(el("span", "pat", g.pat));
    body.append(el("p", "", g.text));
    const foot = el("div", "foot");
    const a = el("a", "", "இலக்கணத்தில் படிக்க");
    if (window.icon) a.append(window.icon("external-link"));
    a.href = DOCS + "#" + g.doc;
    const docsPath = new URL(DOCS, document.baseURI).pathname;
    if (location.pathname === docsPath || location.pathname === docsPath.replace(/\.html$/, "")) a.addEventListener("click", hide);
    else { a.target = "_blank"; a.rel = "noopener"; }
    foot.append(a, el("span", "", "Esc · மூட"));
    p.append(el("div", "arrow"), bar, body, foot);
    p.setAttribute("aria-label", term);
  }
  function place(target) {
    const p = pop, r = target.getBoundingClientRect();
    p.classList.remove("above");
    const w = p.offsetWidth, hgt = p.offsetHeight, gap = 10;
    let left = r.left + r.width / 2 - w / 2;
    left = Math.max(8, Math.min(left, innerWidth - w - 8));
    let top = r.bottom + gap;
    if (top + hgt > innerHeight - 8 && r.top - gap - hgt > 8) { top = r.top - gap - hgt; p.classList.add("above"); }
    p.style.left = left + "px";
    p.style.top = top + "px";
    p.style.setProperty("--ox", Math.max(16, Math.min(w - 16, r.left + r.width / 2 - left)) + "px");
  }
  function show(target, pin) {
    clearTimeout(hideT); clearTimeout(showT);
    if (current && current !== target) current.classList.remove("open");
    current = target;
    pinned = !!pin;
    fill(target.dataset.term);
    target.classList.add("open");
    pop.classList.remove("show");
    place(target);
    requestAnimationFrame(() => pop.classList.add("show"));
  }
  function hide() {
    clearTimeout(showT); clearTimeout(hideT);
    if (pop) pop.classList.remove("show");
    if (current) current.classList.remove("open");
    current = null; pinned = false;
  }
  function hideSoon() { clearTimeout(hideT); hideT = setTimeout(hide, 220); }

  document.addEventListener("mouseover", e => {
    const t = e.target.closest?.(".term");
    if (!t || pinned) return;
    clearTimeout(hideT);
    if (t === current) return;
    clearTimeout(showT);
    showT = setTimeout(() => show(t, false), current ? 80 : 380);
  });
  document.addEventListener("mouseout", e => {
    const t = e.target.closest?.(".term");
    if (t && !pinned && !t.contains(e.relatedTarget)) { clearTimeout(showT); hideSoon(); }
  });
  document.addEventListener("click", e => {
    const t = e.target.closest?.(".term");
    if (t) { e.preventDefault(); e.stopPropagation(); (current === t && pinned) ? hide() : show(t, true); return; }
    if (pop && !pop.contains(e.target)) hide();
  }, true);
  // Keyboard focus opens the popover; a mouse press is left to the click handler.
  let pressing = false;
  document.addEventListener("mousedown", () => { pressing = true; setTimeout(() => (pressing = false), 0); }, true);
  document.addEventListener("focusin", e => { if (!pressing && e.target.classList?.contains("term")) show(e.target, true); });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && current) { const t = current; hide(); t.focus?.(); }
    if ((e.key === "Enter" || e.key === " ") && e.target.classList?.contains("term")) { e.preventDefault(); show(e.target, true); }
  });
  addEventListener("scroll", () => { if (current && pop?.classList.contains("show")) place(current); }, { passive: true });
  addEventListener("resize", hide);

  /* ───────── font menu ───────── */
  const FONTS = [
    { key: "anek", name: "Anek Tamil", family: '"Anek Tamil"', range: [300, 700], meta: "நவீன, அகன்ற வடிவம் · எடை 300–700" },
    { key: "noto", name: "Noto Sans Tamil", family: '"Noto Sans Tamil"', range: [100, 900], meta: "தெளிவான, பழக்கமான வடிவம் · எடை 100–900" },
  ];
  function setFont(key) {
    document.documentElement.dataset.font = key;
    try { localStorage.setItem("yaappu-font", key); } catch (e) {}
    document.querySelectorAll(".menu [data-font]").forEach(b => b.setAttribute("aria-checked", String(b.dataset.font === key)));
    const cur = FONTS.find(f => f.key === key) || FONTS[0];
    const lbl = document.querySelector(".fontmenu > button .lbl");
    if (lbl) lbl.textContent = cur.name.replace(" Tamil", "");
  }
  function fontMenu() {
    const theme = document.querySelector(".nav .theme");
    if (!theme || document.querySelector(".fontmenu")) return;
    const ic = n => (window.icon ? window.icon(n) : document.createTextNode(""));
    const wrap = document.createElement("div");
    wrap.className = "fontmenu";
    const btn = document.createElement("button");
    btn.type = "button";
    btn.setAttribute("aria-haspopup", "menu");
    btn.setAttribute("aria-expanded", "false");
    btn.title = "எழுத்துரு";
    const lbl = document.createElement("span"); lbl.className = "lbl";
    const chev = ic("chevron-down"); chev.classList?.add("chev");
    btn.append(ic("type"), lbl, chev);
    const menu = document.createElement("div");
    menu.className = "menu";
    menu.setAttribute("role", "menu");
    menu.innerHTML = '<div class="mh">எழுத்துரு · இடைமுகம்</div>';
    for (const f of FONTS) {
      const item = document.createElement("button");
      item.type = "button";
      item.setAttribute("role", "menuitemradio");
      item.dataset.font = f.key;
      item.style.fontFamily = f.family + ", sans-serif";
      item.append(ic("check"));
      const name = document.createElement("span"); name.className = "fname"; name.textContent = f.name + " · யாப்பு";
      const meta = document.createElement("span"); meta.className = "fmeta"; meta.textContent = f.meta;
      const w = document.createElement("span"); w.className = "weights";
      // A sample at each end of the range and in the middle.
      for (const wt of [f.range[0], Math.round((f.range[0] + f.range[1]) / 200) * 100, f.range[1]]) {
        const s = document.createElement("span"); s.style.fontWeight = wt; s.textContent = "அ"; s.title = String(wt); w.append(s);
      }
      item.append(name, meta, w);
      item.addEventListener("click", () => { setFont(f.key); close(); btn.focus(); });
      menu.append(item);
    }
    const note = document.createElement("div"); note.className = "note"; note.textContent = "பாடல் வரிகள் எப்போதும் Noto Serif Tamil எழுத்துருவில் காட்டப்படும்.";
    menu.append(note);
    const open = () => { menu.classList.add("show"); btn.setAttribute("aria-expanded", "true"); menu.querySelector('[aria-checked="true"]')?.focus(); };
    const close = () => { menu.classList.remove("show"); btn.setAttribute("aria-expanded", "false"); };
    btn.addEventListener("click", e => { e.stopPropagation(); menu.classList.contains("show") ? close() : open(); });
    document.addEventListener("click", e => { if (!wrap.contains(e.target)) close(); });
    menu.addEventListener("keydown", e => {
      const items = [...menu.querySelectorAll("[role=menuitemradio]")];
      const i = items.indexOf(document.activeElement);
      if (e.key === "Escape") { close(); btn.focus(); }
      if (e.key === "ArrowDown") { e.preventDefault(); items[(i + 1) % items.length].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    });
    wrap.append(btn, menu);
    theme.before(wrap);
    setFont(document.documentElement.dataset.font || "anek");
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fontMenu); else fontMenu();

  /* ───────── footer: licence, source, open-source notices ───────── */
  const REPO = "https://github.com/karthikeyan23/yappu-arranger";
  function footer() {
    if (document.querySelector(".site-foot")) return;
    const f = document.createElement("footer");
    f.className = "site-foot";
    const ic = n => (window.icon ? window.icon(n).outerHTML : "");
    f.innerHTML =
      '<a href="' + REPO + '/blob/main/LICENSE" target="_blank" rel="noopener">' + ic("scale") + 'Apache 2.0 உரிமம்</a>' +
      '<a href="' + REPO + '" target="_blank" rel="noopener">' + ic("code-xml") + 'மூல நிரல் · GitHub</a>' +
      '<a href="./urimangal.html">' + ic("heart") + 'திறந்த மூல நன்றி</a>';
    document.body.append(f);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", footer); else footer();

  window.YaappuUI = { loader, attach, glossary: G, setFont, repo: REPO };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
