// Starter: language (Arabic default), theme, copy buttons, video fallback. Replace the copy below.
const T = {
  ar: {
    "nav.watch": "شوفه", "nav.how": "إزاي", "nav.features": "المميزات", "nav.faq": "أسئلة", "nav.cta": "ابدأ",
    "hero.badge": "جملة قصيرة عن المنتج", "hero.title": "عنوان كبير فيه <em class=\"hl\">كلمة</em> مهمة.",
    "hero.lead": "سطرين بيقولوا المنتج بيعمل إيه ولمين.", "hero.cta": "ابدأ مجاناً", "hero.watch": "شوفه شغال",
    "hero.note": "جرّبه في دقيقة", "hero.sticky": "اقتباس قصير أو نتيجة حقيقية",
    "watch.kick": "شوفه", "watch.title": "مش ماكيت. جلسة حقيقية.", "watch.sub": "فيديو قصير من المنتج نفسه.",
    "how.kick": "إزاي", "how.title": "بيشتغل إزاي",
    "how.1.t": "خطوة ١", "how.1.d": "شرح قصير.", "how.2.t": "خطوة ٢", "how.2.d": "شرح قصير.", "how.3.t": "خطوة ٣", "how.3.d": "شرح قصير.",
    "copy": "انسخ", "copied": "اتنسخ",
    "feat.kick": "المميزات", "feat.title": "كل اللي محتاجه",
    "feat.1.t": "ميزة", "feat.1.d": "جملة واحدة.", "feat.2.t": "ميزة", "feat.2.d": "جملة واحدة.", "feat.3.t": "ميزة", "feat.3.d": "جملة واحدة.",
    "faq.kick": "أسئلة", "faq.title": "أسئلة بتتسأل كتير", "faq.1.q": "سؤال؟", "faq.1.a": "إجابة.", "faq.2.q": "سؤال؟", "faq.2.a": "إجابة.",
    "final.title": "جملة الختام.", "final.sub": "سطر يقول الخطوة الجاية.", "foot": "معمول بحب",
  },
  en: {
    "nav.watch": "Watch", "nav.how": "How", "nav.features": "Features", "nav.faq": "FAQ", "nav.cta": "Start",
    "hero.badge": "A short line about the product", "hero.title": "A big headline with one <em class=\"hl\">key</em> word.",
    "hero.lead": "Two lines on what it does and for whom.", "hero.cta": "Start free", "hero.watch": "See it work",
    "hero.note": "try it in a minute", "hero.sticky": "A short quote or a real result",
    "watch.kick": "See it", "watch.title": "Not a mock-up. A real session.", "watch.sub": "A short video of the real product.",
    "how.kick": "How", "how.title": "How it works",
    "how.1.t": "Step 1", "how.1.d": "Short line.", "how.2.t": "Step 2", "how.2.d": "Short line.", "how.3.t": "Step 3", "how.3.d": "Short line.",
    "copy": "Copy", "copied": "Copied",
    "feat.kick": "Features", "feat.title": "Everything you need",
    "feat.1.t": "Feature", "feat.1.d": "One sentence.", "feat.2.t": "Feature", "feat.2.d": "One sentence.", "feat.3.t": "Feature", "feat.3.d": "One sentence.",
    "faq.kick": "FAQ", "faq.title": "Questions", "faq.1.q": "Question?", "faq.1.a": "Answer.", "faq.2.q": "Question?", "faq.2.a": "Answer.",
    "final.title": "The closing line.", "final.sub": "One line on the next step.", "foot": "Made with care",
  },
};
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };
let lang = store.get("lang") || "ar";
const t = (k) => T[lang][k] ?? T.en[k] ?? k;

function applyLang() {
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  $$("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
  $$("[data-i18n-html]").forEach((el) => (el.innerHTML = t(el.dataset.i18nHtml)));
  $$("#lang button").forEach((b) => b.classList.toggle("on", b.dataset.value === lang));
  document.title = t("hero.title").replace(/<[^>]+>/g, "");
  if (window.nbScan) { nbScan(); nbRefit(); }
}
function applyTheme() {
  const th = store.get("theme") || "auto";
  if (th === "auto") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = th;
}
document.addEventListener("DOMContentLoaded", () => {
  applyTheme(); applyLang();
  $$("#lang button").forEach((b) => (b.onclick = () => { lang = b.dataset.value; store.set("lang", lang); applyLang(); }));
  $("#theme").onclick = () => { const o = ["auto", "dark", "light"], n = store.get("theme") || "auto"; store.set("theme", o[(o.indexOf(n) + 1) % 3]); applyTheme(); };
  $$(".copy").forEach((b) => (b.onclick = async () => {
    try { await navigator.clipboard.writeText(b.parentElement.querySelector("code").textContent); b.textContent = t("copied"); setTimeout(() => (b.textContent = t("copy")), 1500); } catch {}
  }));
  // hide the video card if the file is missing
  const v = $("#video-card video"); if (v) v.querySelector("source").addEventListener("error", () => ($("#video-card").hidden = true));
});
