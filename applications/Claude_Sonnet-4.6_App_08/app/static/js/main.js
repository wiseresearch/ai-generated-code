/* =============================================
   RéservaSalle — Global JavaScript
   ============================================= */

document.addEventListener("DOMContentLoaded", () => {

  // Auto-dismiss flash alerts after 5 seconds
  document.querySelectorAll(".alert.alert-dismissible").forEach((alert) => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 5000);
  });

  // Highlight active nav links based on current path
  const path = window.location.pathname;
  document.querySelectorAll(".navbar .nav-link").forEach((link) => {
    if (link.getAttribute("href") === path) {
      link.classList.add("active");
    }
  });

  // Confirm before submitting destructive forms (data-confirm attribute)
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!confirm(form.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });

  // Set default start/end datetimes when opening the create form
  const startInput = document.getElementById("start_datetime");
  const endInput   = document.getElementById("end_datetime");
  if (startInput && !startInput.value) {
    const now = new Date();
    now.setMinutes(Math.ceil(now.getMinutes() / 30) * 30, 0, 0);
    const end = new Date(now.getTime() + 60 * 60 * 1000);

    const fmt = (d) => d.toISOString().slice(0, 16);
    startInput.value = fmt(now);
    if (endInput && !endInput.value) {
      endInput.value = fmt(end);
    }
  }

});
