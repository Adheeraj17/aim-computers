const state = {
  courses: [],
  activeCategory: "All",
  searchQuery: "",
  activeTab: "registrations",
};

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function showAlert(el, message, type) {
  el.textContent = message;
  el.className = `alert ${type === "success" ? "alert-success" : "alert-error"}`;
  el.classList.remove("hidden");
}

function hideAlert(el) {
  el.classList.add("hidden");
}

async function checkHealth() {
  const badge = document.getElementById("dbStatusBadge");
  const text = document.getElementById("dbStatusText");
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    if (data.db_connected) {
      badge.className = "db-badge db-ok";
      text.textContent = `MySQL Connected (${data.database})`;
    } else {
      badge.className = "db-badge db-err";
      text.textContent = "MySQL Setup Needed (.env)";
    }
  } catch {
    badge.className = "db-badge db-err";
    text.textContent = "Backend Offline";
  }
}

async function loadCourses() {
  try {
    const res = await fetch("/api/courses");
    const data = await res.json();
    state.courses = data.courses || [];
    populateCourseSelect();
    renderCourses();
  } catch {
    document.getElementById("coursesGrid").innerHTML =
      "<p>Unable to load courses right now. Please refresh the page.</p>";
  }
}

function populateCourseSelect() {
  const select = document.getElementById("regCourse");
  const currentVal = select.value;
  select.innerHTML = '<option value="">-- Choose a Course --</option>';
  state.courses.forEach((course) => {
    const opt = document.createElement("option");
    opt.value = course.title;
    opt.textContent = `${course.title} (${course.duration})`;
    select.appendChild(opt);
  });
  if (currentVal) select.value = currentVal;
}

function renderCourses() {
  const grid = document.getElementById("coursesGrid");
  const query = state.searchQuery.trim().toLowerCase();

  const filtered = state.courses.filter((c) => {
    const catMatch = state.activeCategory === "All" || c.category === state.activeCategory;
    const text = `${c.title} ${c.category} ${c.description} ${c.topics}`.toLowerCase();
    const searchMatch = !query || text.includes(query);
    return catMatch && searchMatch;
  });

  if (!filtered.length) {
    grid.innerHTML = `<div class="course-card"><p>No courses match "${escapeHtml(state.searchQuery)}".</p></div>`;
    return;
  }

  grid.innerHTML = filtered
    .map((c) => {
      const topics = String(c.topics || "")
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean)
        .map((t) => `<span class="topic-chip">${escapeHtml(t)}</span>`)
        .join("");

      return `
        <article class="course-card">
          <div>
            <div class="course-top">
              <span class="course-category">${escapeHtml(c.category)}</span>
              <span class="course-duration">${escapeHtml(c.duration)}</span>
            </div>
            <h3>${escapeHtml(c.title)}</h3>
            <p class="course-desc">${escapeHtml(c.description)}</p>
            <div class="topics-list">${topics}</div>
          </div>
          <div class="course-footer">
            <div class="course-fee">
              <strong>₹${Number(c.fee_inr || 0).toLocaleString("en-IN")}</strong>
              <span>${escapeHtml(c.level)}</span>
            </div>
            <button type="button" class="btn btn-primary btn-sm enroll-course-btn" data-course="${escapeHtml(c.title)}">
              Register →
            </button>
          </div>
        </article>
      `;
    })
    .join("");

  grid.querySelectorAll(".enroll-course-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const courseTitle = btn.getAttribute("data-course");
      const select = document.getElementById("regCourse");
      select.value = courseTitle;
      document.getElementById("register").scrollIntoView({ behavior: "smooth" });
      document.getElementById("regFullName").focus();
    });
  });
}

async function loadRecords() {
  const alertEl = document.getElementById("recordsAlert");
  const regBody = document.getElementById("registrationsTableBody");
  const contactBody = document.getElementById("contactsTableBody");
  hideAlert(alertEl);

  try {
    const [regRes, contactRes] = await Promise.all([
      fetch("/api/registrations"),
      fetch("/api/contacts"),
    ]);
    const regData = await regRes.json();
    const contactData = await contactRes.json();

    if (!regRes.ok || !regData.success) {
      showAlert(alertEl, regData.error || "MySQL database is not connected.", "error");
      regBody.innerHTML = '<tr><td colspan="8" class="empty-cell">Connect MySQL in .env to view saved registrations.</td></tr>';
      contactBody.innerHTML = '<tr><td colspan="7" class="empty-cell">Connect MySQL in .env to view saved inquiries.</td></tr>';
      return;
    }

    const regs = regData.registrations || [];
    const contacts = contactData.contacts || [];
    document.getElementById("regCount").textContent = regs.length;
    document.getElementById("contactCount").textContent = contacts.length;

    regBody.innerHTML = regs.length
      ? regs
          .map(
            (r) => `
          <tr>
            <td><strong>${escapeHtml(r.registration_no)}</strong></td>
            <td>${escapeHtml(r.full_name)}</td>
            <td>${escapeHtml(r.course_name)}</td>
            <td>${escapeHtml(r.batch_timing)}</td>
            <td>${escapeHtml(r.phone)}</td>
            <td>${escapeHtml(r.email)}</td>
            <td>${escapeHtml(r.education_qualification || "-")}</td>
            <td>${escapeHtml(r.registered_at)}</td>
          </tr>
        `
          )
          .join("")
      : '<tr><td colspan="8" class="empty-cell">No student registrations saved yet. Register above to test!</td></tr>';

    contactBody.innerHTML = contacts.length
      ? contacts
          .map(
            (m) => `
          <tr>
            <td>#${escapeHtml(m.id)}</td>
            <td>${escapeHtml(m.name)}</td>
            <td>${escapeHtml(m.email)}</td>
            <td>${escapeHtml(m.phone || "-")}</td>
            <td>${escapeHtml(m.subject)}</td>
            <td>${escapeHtml(m.message)}</td>
            <td>${escapeHtml(m.created_at)}</td>
          </tr>
        `
          )
          .join("")
      : '<tr><td colspan="7" class="empty-cell">No contact inquiries saved yet.</td></tr>';
  } catch {
    showAlert(alertEl, "Failed to load database records from the server.", "error");
  }
}

function setupForms() {
  const regForm = document.getElementById("registrationForm");
  const regAlert = document.getElementById("regAlert");
  const regReceipt = document.getElementById("regReceipt");
  const regBtn = document.getElementById("regSubmitBtn");

  regForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideAlert(regAlert);
    regReceipt.classList.add("hidden");

    const payload = Object.fromEntries(new FormData(regForm).entries());
    regBtn.disabled = true;
    regBtn.textContent = "Saving to MySQL...";

    try {
      const res = await fetch("/api/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (!res.ok || !data.success) {
        showAlert(regAlert, data.error || "Registration failed.", "error");
        return;
      }

      const reg = data.registration;
      document.getElementById("receiptRegNo").textContent = reg.registration_no;
      document.getElementById("receiptDetails").innerHTML = `
        <div><strong>Student:</strong> ${escapeHtml(reg.full_name)}</div>
        <div><strong>Course:</strong> ${escapeHtml(reg.course_name)}</div>
        <div><strong>Batch:</strong> ${escapeHtml(reg.batch_timing)}</div>
        <div><strong>Phone:</strong> ${escapeHtml(reg.phone)}</div>
        <div><strong>Email:</strong> ${escapeHtml(reg.email)}</div>
        <div><strong>Saved At:</strong> ${escapeHtml(reg.registered_at)}</div>
      `;
      regReceipt.classList.remove("hidden");
      showAlert(regAlert, data.message, "success");
      regForm.reset();
      await Promise.all([checkHealth(), loadRecords()]);
    } catch {
      showAlert(regAlert, "Network error while submitting registration.", "error");
    } finally {
      regBtn.disabled = false;
      regBtn.textContent = "Complete Registration & Save to MySQL";
    }
  });

  const contactForm = document.getElementById("contactForm");
  const contactAlert = document.getElementById("contactAlert");
  const contactBtn = document.getElementById("contactSubmitBtn");

  contactForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideAlert(contactAlert);

    const payload = Object.fromEntries(new FormData(contactForm).entries());
    contactBtn.disabled = true;
    contactBtn.textContent = "Sending...";

    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (!res.ok || !data.success) {
        showAlert(contactAlert, data.error || "Could not send message.", "error");
        return;
      }

      showAlert(contactAlert, data.message, "success");
      contactForm.reset();
      await Promise.all([checkHealth(), loadRecords()]);
    } catch {
      showAlert(contactAlert, "Network error while sending message.", "error");
    } finally {
      contactBtn.disabled = false;
      contactBtn.textContent = "Send Message";
    }
  });
}

function setupControls() {
  const navToggle = document.getElementById("navToggle");
  const mainNav = document.getElementById("mainNav");
  navToggle.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  mainNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      mainNav.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  document.getElementById("categoryFilters").addEventListener("click", (e) => {
    const btn = e.target.closest(".filter-btn");
    if (!btn) return;
    document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.activeCategory = btn.getAttribute("data-category");
    renderCourses();
  });

  document.getElementById("courseSearch").addEventListener("input", (e) => {
    state.searchQuery = e.target.value;
    renderCourses();
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const tab = btn.getAttribute("data-tab");
      document.getElementById("registrationsPanel").classList.toggle("hidden", tab !== "registrations");
      document.getElementById("contactsPanel").classList.toggle("hidden", tab !== "contacts");
    });
  });

  document.getElementById("refreshRecordsBtn").addEventListener("click", () => {
    checkHealth();
    loadRecords();
  });
}

document.addEventListener("DOMContentLoaded", () => {
  setupControls();
  setupForms();
  checkHealth();
  loadCourses();
  loadRecords();
});
