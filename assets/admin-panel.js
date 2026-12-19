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
