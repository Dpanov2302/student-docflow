document.addEventListener("DOMContentLoaded", () => {
  const fileInputs = document.querySelectorAll('input[type="file"]');
  fileInputs.forEach((input) => {
    input.addEventListener("change", () => {
      if (input.files.length && input.files[0].size > 20 * 1024 * 1024) {
        alert("Файл больше 20 МБ. Для учебного стенда лучше загрузить файл меньшего размера.");
        input.value = "";
      }
    });
  });
});
