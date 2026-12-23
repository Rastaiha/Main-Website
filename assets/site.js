const menu = document.querySelector("#menu");
menu.addEventListener("click", () => {
  const open = document.querySelector("#nav").classList.toggle("open");
  menu.setAttribute("aria-expanded", String(open));
});
document.querySelectorAll("nav a").forEach(link => link.addEventListener("click", () => {
  menu.setAttribute("aria-expanded","false");
  document.querySelector("#nav").classList.remove("open");
}));
document.querySelectorAll(".swap").forEach(button => button.addEventListener("click", () => {
  const img = button.parentElement.querySelector("img");
  delete img.dataset.missing;
  img.alt = button.parentElement.querySelector("h3").textContent;
  [img.src, button.dataset.src] = [button.dataset.src, img.src];
}));

function displayMissing(img) {
  if (!(img instanceof HTMLImageElement) || img.dataset.missing || !img.closest('main')) return;
  img.dataset.missing = '1';
  img.alt = 'این عکس یافت نشده است. جایگزینش کنید.';
  img.removeAttribute('srcset');
  img.src = document.body.dataset.fallback;
  if (img.closest('.cards > a')) img.parentElement.href = img.src;
}
document.addEventListener('error', event => displayMissing(event.target), true);
document.querySelectorAll('main img').forEach(img => {
  if (img.complete && !img.naturalWidth) displayMissing(img);
});


const controls = document.querySelector(".switches");
if (controls) {
  const photos = Array.from(document.querySelectorAll(".print"));
  let current = 0;
  function showPhoto(step) {
    photos[current].hidden = true;
    current = (current + step + photos.length) % photos.length;
    photos[current].hidden = false;
  }
  controls.hidden = false;
  controls.querySelectorAll("button").forEach(button => {
    button.addEventListener("click", () => showPhoto(Number(button.dataset.step)));
  });
  const stack = controls.closest(".print-stack");
  stack.addEventListener("keydown", event => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    showPhoto(event.key === "ArrowLeft" ? 1 : -1);
    if (event.target.matches(".print")) photos[current].focus();
  });
}
