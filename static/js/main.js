// =============================================
//  EduCloud – Student Result Management System
//  Main JavaScript  (vanilla JS, no dependencies)
// =============================================

/* ── TOAST NOTIFICATIONS ─────────────────── */
function showToast(message, type = 'info', duration = 4000) {
  const icons = { success:'fa-check-circle', error:'fa-times-circle', info:'fa-info-circle', warning:'fa-exclamation-triangle' };
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<i class="fas ${icons[type] || icons.info}"></i> ${message}`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'opacity .3s, transform .3s';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    setTimeout(() => toast.remove(), 320);
  }, duration);
}

/* ── MODAL HELPERS ───────────────────────── */
function openModal(id) {
  const el = document.getElementById(id);
  if (el) { el.classList.add('active'); document.body.style.overflow = 'hidden'; }
}
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) { el.classList.remove('active'); document.body.style.overflow = ''; }
}
document.addEventListener('click', e => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('active');
    document.body.style.overflow = '';
  }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-overlay.active').forEach(m => {
      m.classList.remove('active');
      document.body.style.overflow = '';
    });
  }
});

/* ── TABLE SEARCH ────────────────────────── */
function initTableSearch(inputId, tableId) {
  const input = document.getElementById(inputId);
  const tbody = document.querySelector(`#${tableId} tbody`);
  if (!input || !tbody) return;
  input.addEventListener('input', () => {
    const q = input.value.toLowerCase().trim();
    Array.from(tbody.rows).forEach(row => {
      row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });
}

/* ── GRADING LOGIC ───────────────────────── */
function calculateGrade(pct) {
  if (pct >= 90) return 'A+';
  if (pct >= 80) return 'A';
  if (pct >= 70) return 'B+';
  if (pct >= 60) return 'B';
  if (pct >= 50) return 'C';
  return 'Fail';
}
function getGradeBadgeClass(grade) {
  return { 'A+':'badge-aplus','A':'badge-a','B+':'badge-bplus','B':'badge-b','C':'badge-c','Fail':'badge-fail' }[grade] || 'badge-c';
}
function calculateResult(subjects, maxPerSubject = 100, minPassing = 40) {
  if (!subjects || !subjects.length) return null;
  const total   = subjects.reduce((s, sub) => s + (Number(sub.marks) || 0), 0);
  const maximum = subjects.length * maxPerSubject;
  const pct     = maximum ? parseFloat(((total / maximum) * 100).toFixed(2)) : 0;
  const anyFail = subjects.some(sub => Number(sub.marks) < minPassing);
  if (anyFail) return { total, max_total: maximum, percentage: pct, grade: 'Fail', status: 'FAIL' };
  const status = pct >= 40 ? 'PASS' : 'FAIL';
  const grade  = status === 'PASS' ? calculateGrade(pct) : 'Fail';
  return { total, max_total: maximum, percentage: pct, grade, status };
}

/* ── SUBJECT ROWS (Result modal) ─────────── */
function initSubjectRows(containerId) {
  if (!document.getElementById(containerId)) return;
  if (document.getElementById(containerId).children.length === 0) addSubjectRow();
}

function addSubjectRow(name = '', marks = '') {
  const container = document.getElementById('subjects-container');
  if (!container) return;
  const row = document.createElement('div');
  row.className = 'subjects-row';
  row.innerHTML = `
    <input type="text"   class="form-control subject-name"  placeholder="Subject name e.g. Mathematics" value="${name}"  required>
    <input type="number" class="form-control marks-input subject-marks" placeholder="Marks" min="0" max="100" value="${marks}" required>
    <button type="button" class="btn-remove-subject" title="Remove subject" onclick="this.closest('.subjects-row').remove();updateCalcPreview();">
      <i class="fas fa-times"></i>
    </button>`;
  row.querySelectorAll('input').forEach(i => i.addEventListener('input', updateCalcPreview));
  container.appendChild(row);
  updateCalcPreview();
}

function getSubjectsFromForm() {
  const container = document.getElementById('subjects-container');
  if (!container) return [];
  return Array.from(container.querySelectorAll('.subjects-row'))
    .map(row => ({
      name:  (row.querySelector('.subject-name')?.value  || '').trim(),
      marks: parseInt(row.querySelector('.subject-marks')?.value) || 0
    }))
    .filter(s => s.name);
}

function updateCalcPreview() {
  const preview = document.getElementById('calc-preview');
  if (!preview) return;
  const subjects = getSubjectsFromForm();
  if (!subjects.length) { preview.style.display = 'none'; return; }
  const result = calculateResult(subjects);
  if (!result) return;
  preview.style.display = 'grid';
  document.getElementById('preview-total').textContent      = `${result.total} / ${result.max_total}`;
  document.getElementById('preview-percentage').textContent = `${result.percentage}%`;
  document.getElementById('preview-grade').textContent      = result.grade;
  const statusEl = document.getElementById('preview-status');
  statusEl.textContent = result.status;
  statusEl.className   = result.status === 'PASS' ? 'badge badge-pass' : 'badge badge-fail';
}

/* ── API HELPER ──────────────────────────── */
async function apiRequest(url, method = 'GET', data = null) {
  const opts = { method, headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' } };
  if (data) opts.body = JSON.stringify(data);
  const res  = await fetch(url, opts);
  const json = await res.json();
  if (!res.ok) throw new Error(json.error || json.message || `Request failed (${res.status})`);
  return json;
}

/* ── CONFIRM DELETE ──────────────────────── */
function confirmDelete(message, onConfirm) {
  const overlay = document.getElementById('confirm-modal');
  if (!overlay) { if (confirm(message)) onConfirm(); return; }
  document.getElementById('confirm-message').textContent = message;
  openModal('confirm-modal');
  const btn = document.getElementById('confirm-yes');
  const newBtn = btn.cloneNode(true); // remove old listeners
  btn.parentNode.replaceChild(newBtn, btn);
  newBtn.addEventListener('click', () => { closeModal('confirm-modal'); onConfirm(); });
}

// =============================================
//  STUDENTS PAGE
// =============================================
async function loadStudents() {
  const tbody = document.getElementById('students-tbody');
  if (!tbody) return;
  tbody.innerHTML = '<tr><td colspan="7"><div class="loading-overlay"><div class="spinner"></div><span>Loading…</span></div></td></tr>';
  try {
    const data = await apiRequest('/api/students/all');
    const list = data.students || [];
    if (!list.length) {
      tbody.innerHTML = '<tr><td colspan="7"><div class="empty-state"><i class="fas fa-users"></i><p>No students yet. Click "Add Student" to begin.</p></div></td></tr>';
      return;
    }
    tbody.innerHTML = list.map(s => `
      <tr>
        <td><strong>${s.usn}</strong></td>
        <td>${s.name}</td>
        <td><span class="badge badge-dept">${s.department}</span></td>
        <td><span class="badge badge-sem">Sem ${s.semester}</span></td>
        <td>${s.academic_year}</td>
        <td><a href="mailto:${s.email}" style="color:var(--primary);">${s.email}</a></td>
        <td style="white-space:nowrap;">
          <button class="btn btn-sm btn-light" onclick="editStudent('${s.usn}')" title="Edit"><i class="fas fa-edit"></i></button>
          &nbsp;
          <button class="btn btn-sm btn-danger" onclick="deleteStudent('${s.usn}','${s.name.replace(/'/g,"\\'")}')"><i class="fas fa-trash"></i></button>
        </td>
      </tr>`).join('');
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7"><div class="alert alert-error"><i class="fas fa-exclamation-circle"></i> ${err.message}</div></td></tr>`;
  }
}

let _editingUSN = null;

function openAddStudentModal() {
  _editingUSN = null;
  document.getElementById('student-modal-title').innerHTML = '<i class="fas fa-user-plus" style="color:var(--primary)"></i> Add New Student';
  document.getElementById('student-form').reset();
  const usnField = document.getElementById('s-usn');
  if (usnField) usnField.disabled = false;
  openModal('student-modal');
}

async function editStudent(usn) {
  try {
    const data    = await apiRequest('/api/students/all');
    const student = (data.students || []).find(s => s.usn === usn);
    if (!student) { showToast('Student not found', 'error'); return; }
    _editingUSN = usn;
    document.getElementById('student-modal-title').innerHTML = '<i class="fas fa-edit" style="color:var(--primary)"></i> Edit Student';
    document.getElementById('s-usn').value   = student.usn;
    document.getElementById('s-usn').disabled = true;
    document.getElementById('s-name').value  = student.name;
    document.getElementById('s-dept').value  = student.department;
    document.getElementById('s-sem').value   = student.semester;
    document.getElementById('s-year').value  = student.academic_year;
    document.getElementById('s-email').value = student.email;
    openModal('student-modal');
  } catch (err) { showToast(err.message, 'error'); }
}

async function saveStudent() {
  const form = document.getElementById('student-form');
  if (!form.checkValidity()) { form.reportValidity(); return; }
  const payload = {
    usn:           document.getElementById('s-usn').value.trim().toUpperCase(),
    name:          document.getElementById('s-name').value.trim(),
    department:    document.getElementById('s-dept').value,
    semester:      document.getElementById('s-sem').value,
    academic_year: document.getElementById('s-year').value.trim(),
    email:         document.getElementById('s-email').value.trim()
  };
  const btn = document.getElementById('save-student-btn');
  btn.disabled = true;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving…';
  try {
    if (_editingUSN) {
      await apiRequest(`/api/students/${_editingUSN}`, 'PUT', payload);
      showToast('Student updated successfully!', 'success');
    } else {
      await apiRequest('/api/students', 'POST', payload);
      showToast(`Student ${payload.name} added!`, 'success');
    }
    closeModal('student-modal');
    loadStudents();
  } catch (err) { showToast(err.message, 'error'); }
  finally { btn.disabled = false; btn.innerHTML = '<i class="fas fa-save"></i> Save Student'; }
}

async function deleteStudent(usn, name) {
  confirmDelete(`Delete student "${name}" (${usn})? Their results will also be deleted.`, async () => {
    try {
      await apiRequest(`/api/students/${usn}`, 'DELETE');
      showToast('Student deleted.', 'success');
      loadStudents();
    } catch (err) { showToast(err.message, 'error'); }
  });
}

// =============================================
//  RESULTS PAGE
// =============================================
async function loadResults(semFilter = '') {
  const tbody = document.getElementById('results-tbody');
  if (!tbody) return;
  tbody.innerHTML = '<tr><td colspan="7"><div class="loading-overlay"><div class="spinner"></div><span>Loading…</span></div></td></tr>';
  try {
    const data = await apiRequest('/api/results/all');
    let list   = data.results || [];
    if (semFilter) list = list.filter(r => String(r.semester) === String(semFilter));
    if (!list.length) {
      tbody.innerHTML = '<tr><td colspan="7"><div class="empty-state"><i class="fas fa-clipboard-list"></i><p>No results found.</p></div></td></tr>';
      return;
    }
    tbody.innerHTML = list.map(r => `
      <tr>
        <td><strong>${r.usn}</strong></td>
        <td>${r.student_name || '–'}</td>
        <td><span class="badge badge-sem">Sem ${r.semester}</span></td>
        <td><strong>${r.percentage}%</strong></td>
        <td><span class="badge ${getGradeBadgeClass(r.grade)}">${r.grade}</span></td>
        <td><span class="badge ${r.status === 'PASS' ? 'badge-pass' : 'badge-fail'}">${r.status}</span></td>
        <td style="white-space:nowrap;">
          <button class="btn btn-sm btn-light" onclick="editResult('${r.result_id}')"><i class="fas fa-edit"></i></button>
          &nbsp;
          <button class="btn btn-sm btn-danger" onclick="deleteResult('${r.result_id}','${r.usn}')"><i class="fas fa-trash"></i></button>
        </td>
      </tr>`).join('');
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7"><div class="alert alert-error"><i class="fas fa-exclamation-circle"></i> ${err.message}</div></td></tr>`;
  }
}

let _editingResultId = null;

async function openAddResultModal() {
  _editingResultId = null;
  document.getElementById('result-modal-title').innerHTML = '<i class="fas fa-plus-circle" style="color:var(--primary)"></i> Add Examination Result';
  document.getElementById('result-form').reset();
  const container = document.getElementById('subjects-container');
  if (container) { container.innerHTML = ''; addSubjectRow(); }
  document.getElementById('calc-preview').style.display = 'none';
  // Populate USN datalist
  try {
    const d  = await apiRequest('/api/students/all');
    const dl = document.getElementById('usn-datalist');
    if (dl) dl.innerHTML = (d.students || []).map(s => `<option value="${s.usn}">${s.usn} – ${s.name}</option>`).join('');
  } catch {}
  openModal('result-modal');
}

async function editResult(resultId) {
  try {
    const data   = await apiRequest('/api/results/all');
    const result = (data.results || []).find(r => r.result_id === resultId);
    if (!result) { showToast('Result not found', 'error'); return; }
    _editingResultId = resultId;
    document.getElementById('result-modal-title').innerHTML = '<i class="fas fa-edit" style="color:var(--primary)"></i> Edit Result';
    document.getElementById('r-usn').value = result.usn;
    document.getElementById('r-sem').value = result.semester;
    const container = document.getElementById('subjects-container');
    container.innerHTML = '';
    (result.subjects || []).forEach(s => addSubjectRow(s.name, s.marks));
    updateCalcPreview();
    openModal('result-modal');
  } catch (err) { showToast(err.message, 'error'); }
}

async function saveResult() {
  const usn      = document.getElementById('r-usn')?.value?.trim().toUpperCase();
  const sem      = document.getElementById('r-sem')?.value?.trim();
  const subjects = getSubjectsFromForm();
  if (!usn)             { showToast('Please enter USN', 'warning'); return; }
  if (!sem)             { showToast('Please select semester', 'warning'); return; }
  if (!subjects.length) { showToast('Add at least one subject', 'warning'); return; }

  const btn = document.getElementById('save-result-btn');
  btn.disabled = true;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving…';
  try {
    const payload = { usn, semester: sem, subjects, max_marks_per_subject: 100 };
    if (_editingResultId) {
      await apiRequest(`/api/results/${_editingResultId}`, 'PUT', payload);
      showToast('Result updated!', 'success');
    } else {
      await apiRequest('/api/results', 'POST', payload);
      showToast('Result added!', 'success');
    }
    closeModal('result-modal');
    const filter = document.getElementById('sem-filter')?.value || '';
    loadResults(filter);
  } catch (err) { showToast(err.message, 'error'); }
  finally { btn.disabled = false; btn.innerHTML = '<i class="fas fa-save"></i> Save Result'; }
}

async function deleteResult(resultId, usn) {
  confirmDelete(`Delete result for USN "${usn}"? This cannot be undone.`, async () => {
    try {
      await apiRequest(`/api/results/${resultId}`, 'DELETE');
      showToast('Result deleted.', 'success');
      loadResults(document.getElementById('sem-filter')?.value || '');
    } catch (err) { showToast(err.message, 'error'); }
  });
}

// =============================================
//  DASHBOARD
// =============================================
async function loadDashboardStats() {
  try {
    const data  = await apiRequest('/api/stats');
    const setEl = (id, v) => { const e = document.getElementById(id); if (e) e.textContent = v; };
    setEl('stat-total-students', data.total_students ?? 0);
    setEl('stat-total-results',  data.total_results  ?? 0);
    setEl('stat-avg-pct',        (data.avg_percentage ?? 0).toFixed(1) + '%');
    setEl('stat-passed',         data.students_passed ?? 0);

    const recentS = data.recent_students || [];
    const sTbody  = document.getElementById('recent-students-tbody');
    if (sTbody) {
      sTbody.innerHTML = recentS.length
        ? recentS.map(s => `<tr><td><strong>${s.usn}</strong></td><td>${s.name}</td><td>${s.department}</td><td>Sem ${s.semester}</td></tr>`).join('')
        : '<tr><td colspan="4" style="text-align:center;color:var(--text-muted);padding:20px;">No students yet</td></tr>';
    }

    const recentR = data.recent_results || [];
    const rTbody  = document.getElementById('recent-results-tbody');
    if (rTbody) {
      rTbody.innerHTML = recentR.length
        ? recentR.map(r => `<tr><td>${r.usn}</td><td>Sem ${r.semester}</td><td>${r.percentage}%</td><td><span class="badge ${r.status==='PASS'?'badge-pass':'badge-fail'}">${r.status}</span></td></tr>`).join('')
        : '<tr><td colspan="4" style="text-align:center;color:var(--text-muted);padding:20px;">No results yet</td></tr>';
    }
  } catch (err) { console.error('Stats load error:', err); }
}

// =============================================
//  PRINT / PDF
// =============================================
function printResult() { window.print(); }
function downloadPDF() {
  showToast('In the print dialog, select "Save as PDF" to download.', 'info', 5000);
  setTimeout(() => window.print(), 600);
}

// =============================================
//  INIT ON DOM READY
// =============================================
document.addEventListener('DOMContentLoaded', () => {

  // Mark active sidebar link
  const path = window.location.pathname;
  document.querySelectorAll('.nav-item[data-path]').forEach(el => {
    if (path === el.dataset.path || (el.dataset.path !== '/' && path.startsWith(el.dataset.path))) {
      el.classList.add('active');
    }
  });

  // Students page
  if (document.getElementById('students-tbody')) {
    loadStudents();
    initTableSearch('student-search', 'students-table');
  }

  // Results page
  if (document.getElementById('results-tbody')) {
    loadResults();
    initSubjectRows('subjects-container');
    document.getElementById('sem-filter')?.addEventListener('change', e => loadResults(e.target.value));
  }

  // Dashboard
  if (document.getElementById('stat-total-students')) {
    loadDashboardStats();
  }
});
