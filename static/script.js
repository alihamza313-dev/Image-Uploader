// ---- Delete a post (used on gallery + drafts) ----
function deletePost(postId, cardEl) {
  if (!confirm("Delete this photo? This can't be undone.")) return;

  fetch(`/delete/${postId}`, { method: "DELETE" })
    .then((response) => {
      if (!response.ok) throw new Error("delete failed");
      if (cardEl) {
        cardEl.style.transition = "opacity 0.2s ease";
        cardEl.style.opacity = "0";
        setTimeout(() => cardEl.remove(), 200);
      } else {
        location.reload();
      }
    })
    .catch(() => {
      alert("Couldn't delete that photo. Try again.");
    });
}

// ---- Lightbox: full-size view when a frame is clicked ----
function openLightbox(frameEl) {
  const img = frameEl.querySelector("img");
  const overlay = document.getElementById("lightbox-overlay");
  const lightboxImg = document.getElementById("lightbox-img");
  if (!img || !overlay || !lightboxImg) return;

  lightboxImg.src = img.src;
  lightboxImg.alt = img.alt;
  overlay.classList.add("is-open");
  document.body.style.overflow = "hidden";
}

function closeLightbox() {
  const overlay = document.getElementById("lightbox-overlay");
  if (!overlay) return;
  overlay.classList.remove("is-open");
  document.body.style.overflow = "";
}

function initLightbox() {
  const overlay = document.getElementById("lightbox-overlay");
  if (!overlay) return;

  overlay.addEventListener("click", (e) => {
    if (e.target === overlay) closeLightbox();
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeLightbox();
  });
}

// ---- Mobile sidebar toggle ----
function initSidebarToggle() {
  const sidebar = document.querySelector(".sidebar");
  const overlay = document.querySelector(".sidebar-overlay");
  const toggle = document.querySelector(".topbar-toggle");
  if (!sidebar || !overlay || !toggle) return;

  const close = () => {
    sidebar.classList.remove("is-open");
    overlay.classList.remove("is-open");
  };

  toggle.addEventListener("click", () => {
    sidebar.classList.toggle("is-open");
    overlay.classList.toggle("is-open");
  });

  overlay.addEventListener("click", close);
}

// ---- Dropzone: click-to-browse label + drag state + filename preview ----
function initDropzone() {
  const zone = document.querySelector(".dropzone");
  if (!zone) return;
  const input = zone.querySelector('input[type="file"]');
  const filenameEl = zone.querySelector(".dropzone-filename");
  const hintEl = zone.querySelector(".dropzone-hint");

  const showFile = (file) => {
    if (!file) return;
    if (filenameEl) filenameEl.textContent = file.name;
    if (hintEl) hintEl.style.display = "none";
  };

  input.addEventListener("change", () => showFile(input.files[0]));

  ["dragenter", "dragover"].forEach((evt) =>
    zone.addEventListener(evt, (e) => {
      e.preventDefault();
      zone.classList.add("is-drag");
    })
  );

  ["dragleave", "drop"].forEach((evt) =>
    zone.addEventListener(evt, (e) => {
      e.preventDefault();
      zone.classList.remove("is-drag");
    })
  );

  zone.addEventListener("drop", (e) => {
    const file = e.dataTransfer.files[0];
    if (file) {
      input.files = e.dataTransfer.files;
      showFile(file);
    }
  });
}

// ---- Auto-dismiss success banners ----
function initAutoDismiss() {
  document.querySelectorAll(".alert-success[data-autodismiss]").forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity 0.3s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 300);
    }, 4000);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initSidebarToggle();
  initDropzone();
  initAutoDismiss();
  initLightbox();
});
