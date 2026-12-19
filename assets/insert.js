document.addEventListener("DOMContentLoaded", () => {
  for (const field of document.querySelectorAll("textarea[data-mce-conf], textarea.tinymce")) {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = "image/png,image/jpeg,image/webp";
    const label = document.createElement("label");
    label.textContent = "افزودن عکس به متن ";
    label.append(input);
    field.parentElement.append(label);
    const status = document.createElement("span");
    status.setAttribute("role","status");
    label.after(status);
    input.addEventListener("change", async () => {
      if (!input.files.length) return;
      const data = new FormData();
      data.append("image",input.files[0]);
      data.append("csrfmiddlewaretoken",field.form.elements.csrfmiddlewaretoken.value);
      input.disabled = true;
      status.textContent = "در حال بارگذاری…";
      try {
        const response = await fetch(document.querySelector("#editor-upload").dataset.url,{method:"POST",body:data});
        const result = await response.json();
        if (!response.ok) throw new Error(result.error);
        const editor = window.tinymce.get(field.id);
        editor.insertContent(editor.dom.createHTML("img",{src:result.location,alt:""}));
        status.textContent = "عکس به متن اضافه شد.";
      } catch {
        status.textContent = "بارگذاری انجام نشد. تصویر معتبر تا ۵ مگابایت انتخاب کنید.";
      } finally {
        input.disabled = false;
        input.value = "";
      }
    });
  }
});
