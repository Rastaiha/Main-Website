const menu = document.getElementById("menu-trigger");
const sections = document.getElementById("sections");
if (menu && sections) {
  function toggle(open) {
    menu.setAttribute("aria-expanded", String(open));
    sections.classList.toggle("open", open);
  }
  menu.onclick = () => toggle(!sections.classList.contains("open"));
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && sections.classList.contains("open")) {
      toggle(false);
      menu.focus();
    }
  });
}
const reveal = document.getElementById("reveal");
if (reveal) reveal.onclick = () => {
  const field = document.getElementById("id_password");
  const show = field.type === "password";
  field.type = show ? "text" : "password";
  reveal.textContent = show ? "پنهان" : "نمایش";
  reveal.setAttribute("aria-pressed", String(show));
};
document.querySelectorAll("select[data-filter]").forEach(select => select.addEventListener("change", () => { if(select.value.startsWith("?")) location.assign(select.value); }));

// Localize Django's dual-list chooser after it has built the controls.
window.addEventListener("load", () => {
  document.querySelectorAll(".selector-filter input").forEach(input => { input.placeholder = "جست‌وجو"; });
  const labels = {
    ".selector-available-title .helptext": "موارد دلخواه را انتخاب کنید و با فلش به فهرست انتخاب‌شده ببرید.",
    ".selector-chosen-title .helptext": "برای لغو انتخاب، موارد را با فلش برگردانید.",
    ".selector-chooseall": "انتخاب همه",
    ".selector-clearall": "لغو انتخاب همه"
  };
  for (const [selector, text] of Object.entries(labels)) {
    document.querySelectorAll(selector).forEach(item => { item.textContent = text; });
  }
});
