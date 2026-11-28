"""
Cloud-Based Student Result Management System
Main Flask Application
"""

import os
import uuid
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, session,
    redirect, url_for, jsonify, flash
)

# =============================================
# APP CONFIGURATION
# =============================================
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'educloud-secret-2024-change-in-production')

ADMIN_EMAIL    = os.environ.get('ADMIN_EMAIL',    'admin@school.edu')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Admin@123')

# =============================================
# FIREBASE INITIALIZATION
# =============================================
IS_FIREBASE_AVAILABLE = False
_db = None

try:
    import firebase_admin
    from firebase_admin import credentials, firestore as _fs

    _cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'serviceAccountKey.json')
    if os.path.exists(_cred_path):
        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(_cred_path))
        _db = _fs.client()
        IS_FIREBASE_AVAILABLE = True
        print("✓  Firebase Firestore connected.")
    else:
        print(f"⚠  '{_cred_path}' not found — running in LOCAL demo mode.")
except ImportError:
    print("⚠  firebase-admin not installed — running in LOCAL demo mode.")
except Exception as _e:
    print(f"⚠  Firebase error: {_e} — running in LOCAL demo mode.")

# =============================================
# LOCAL IN-MEMORY DATABASE (demo fallback)
# =============================================
STUDENTS_DB = {
    "CS21001": {"usn":"CS21001","name":"Arjun Sharma",    "department":"Computer Science",          "semester":"5","academic_year":"2023-24","email":"arjun.sharma@example.com",  "created_at":"2024-01-15T10:00:00"},
    "CS21002": {"usn":"CS21002","name":"Priya Patel",     "department":"Computer Science",          "semester":"5","academic_year":"2023-24","email":"priya.patel@example.com",   "created_at":"2024-01-15T10:05:00"},
    "EC21001": {"usn":"EC21001","name":"Rahul Verma",     "department":"Electronics & Communication","semester":"3","academic_year":"2023-24","email":"rahul.verma@example.com",   "created_at":"2024-01-15T10:10:00"},
    "ME21001": {"usn":"ME21001","name":"Sneha Reddy",     "department":"Mechanical Engineering",    "semester":"4","academic_year":"2023-24","email":"sneha.reddy@example.com",   "created_at":"2024-01-15T10:15:00"},
    "CS21003": {"usn":"CS21003","name":"Amit Kumar",      "department":"Computer Science",          "semester":"5","academic_year":"2023-24","email":"amit.kumar@example.com",    "created_at":"2024-01-15T10:20:00"},
}

RESULTS_DB = {
    "RES-CS21001":{"result_id":"RES-CS21001","usn":"CS21001","semester":"5",
        "subjects":[{"name":"Mathematics","marks":88},{"name":"Operating Systems","marks":76},{"name":"Database Management","marks":92},{"name":"Computer Networks","marks":81},{"name":"Python Programming","marks":95}],
        "total_marks":432,"maximum_marks":500,"percentage":86.4,"grade":"A","status":"PASS","created_at":"2024-02-01T10:00:00"},
    "RES-CS21002":{"result_id":"RES-CS21002","usn":"CS21002","semester":"5",
        "subjects":[{"name":"Mathematics","marks":72},{"name":"Operating Systems","marks":65},{"name":"Database Management","marks":78},{"name":"Computer Networks","marks":70},{"name":"Python Programming","marks":68}],
        "total_marks":353,"maximum_marks":500,"percentage":70.6,"grade":"B+","status":"PASS","created_at":"2024-02-01T10:05:00"},
    "RES-EC21001":{"result_id":"RES-EC21001","usn":"EC21001","semester":"3",
        "subjects":[{"name":"Circuit Theory","marks":55},{"name":"Electronics Devices","marks":62},{"name":"Signals & Systems","marks":48},{"name":"Engineering Mathematics","marks":71},{"name":"Applied Physics","marks":66}],
        "total_marks":302,"maximum_marks":500,"percentage":60.4,"grade":"B","status":"PASS","created_at":"2024-02-01T10:10:00"},
    "RES-ME21001":{"result_id":"RES-ME21001","usn":"ME21001","semester":"4",
        "subjects":[{"name":"Thermodynamics","marks":85},{"name":"Fluid Mechanics","marks":78},{"name":"Machine Design","marks":90},{"name":"Engineering Mathematics","marks":82},{"name":"Materials Science","marks":88}],
        "total_marks":423,"maximum_marks":500,"percentage":84.6,"grade":"A","status":"PASS","created_at":"2024-02-01T10:15:00"},
    "RES-CS21003":{"result_id":"RES-CS21003","usn":"CS21003","semester":"5",
        "subjects":[{"name":"Mathematics","marks":35},{"name":"Operating Systems","marks":72},{"name":"Database Management","marks":68},{"name":"Computer Networks","marks":75},{"name":"Python Programming","marks":80}],
        "total_marks":330,"maximum_marks":500,"percentage":66.0,"grade":"Fail","status":"FAIL","created_at":"2024-02-01T10:20:00"},
}

# =============================================
# HELPER FUNCTIONS
# =============================================

def calculate_grade(pct):
    if pct >= 90: return "A+"
    if pct >= 80: return "A"
    if pct >= 70: return "B+"
    if pct >= 60: return "B"
    if pct >= 50: return "C"
    return "Fail"

def calculate_result(subjects, max_per=100, min_pass=40):
    if not subjects:
        return None
    total   = sum(int(s.get("marks", 0)) for s in subjects)
    maximum = len(subjects) * max_per
    pct     = round(total / maximum * 100, 2) if maximum else 0
    any_fail = any(int(s.get("marks", 0)) < min_pass for s in subjects)
    if any_fail:
        return {"total": total, "max_total": maximum, "percentage": pct, "grade": "Fail", "status": "FAIL"}
    grade  = calculate_grade(pct)
    status = "PASS" if pct >= 40 else "FAIL"
    if status == "FAIL":
        grade = "Fail"
    return {"total": total, "max_total": maximum, "percentage": pct, "grade": grade, "status": status}

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Please login to continue.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def api_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated

# =============================================
# FIRESTORE HELPERS
# =============================================

def _fs_students():
    return [d.to_dict() for d in _db.collection('students').stream()]

def _fs_get_student(usn):
    d = _db.collection('students').document(usn).get()
    return d.to_dict() if d.exists else None

def _fs_results():
    out = []
    for d in _db.collection('results').stream():
        r = d.to_dict()
        st = _fs_get_student(r.get('usn',''))
        r['student_name'] = st['name'] if st else 'Unknown'
        out.append(r)
    return out

def _fs_get_result(rid):
    d = _db.collection('results').document(rid).get()
    return d.to_dict() if d.exists else None

def _fs_result_by_usn(usn):
    for d in _db.collection('results').where('usn','==',usn).limit(1).stream():
        return d.to_dict()
    return None

# =============================================
# PAGE ROUTES
# =============================================

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if session.get('admin_logged_in'):
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email','').strip().lower()
        pwd   = request.form.get('password','').strip()
        if email == ADMIN_EMAIL.lower() and pwd == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session['admin_email']     = email
            mode = "Firebase Cloud" if IS_FIREBASE_AVAILABLE else "Local Demo"
            flash(f'Welcome, Administrator! Running in {mode} mode.', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid email or password. Use admin@school.edu / Admin@123', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    mode = "Firebase Cloud" if IS_FIREBASE_AVAILABLE else "Local Demo"
    return render_template('dashboard.html', firebase_mode=mode)

@app.route('/students')
@login_required
def students():
    return render_template('students.html')

@app.route('/results')
@login_required
def results():
    return render_template('results.html')

@app.route('/portal')
def portal():
    return render_template('portal.html')

@app.route('/about')
def about():
    mode = "Firebase Cloud" if IS_FIREBASE_AVAILABLE else "Local Demo Mode"
    return render_template('about.html', firebase_mode=mode)

# =============================================
# STUDENT API
# =============================================

@app.route('/api/students/all')
@api_login_required
def api_all_students():
    try:
        lst = _fs_students() if IS_FIREBASE_AVAILABLE else list(STUDENTS_DB.values())
        return jsonify({"students": lst, "count": len(lst)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/students', methods=['POST'])
@api_login_required
def api_add_student():
    try:
        d   = request.get_json() or {}
        usn = d.get('usn','').strip().upper()
        name= d.get('name','').strip()
        dept= d.get('department','').strip()
        sem = str(d.get('semester','')).strip()
        yr  = d.get('academic_year','').strip()
        em  = d.get('email','').strip()
        if not all([usn, name, dept, sem, yr, em]):
            return jsonify({"error":"All fields are required"}), 400
        if '@' not in em:
            return jsonify({"error":"Invalid email address"}), 400
        exists = _fs_get_student(usn) if IS_FIREBASE_AVAILABLE else STUDENTS_DB.get(usn)
        if exists:
            return jsonify({"error":f"USN '{usn}' already exists"}), 409
        data = {"usn":usn,"name":name,"department":dept,"semester":sem,"academic_year":yr,"email":em,"created_at":datetime.now().isoformat()}
        if IS_FIREBASE_AVAILABLE:
            _db.collection('students').document(usn).set(data)
        else:
            STUDENTS_DB[usn] = data
        return jsonify({"success":True,"message":f"Student {name} added!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/students/<usn>', methods=['PUT'])
@api_login_required
def api_update_student(usn):
    try:
        usn = usn.upper()
        d   = request.get_json() or {}
        exists = _fs_get_student(usn) if IS_FIREBASE_AVAILABLE else STUDENTS_DB.get(usn)
        if not exists:
            return jsonify({"error":f"Student '{usn}' not found"}), 404
        upd = {k: d.get(k, exists[k]) for k in ['name','department','semester','academic_year','email']}
        upd['updated_at'] = datetime.now().isoformat()
        if IS_FIREBASE_AVAILABLE:
            _db.collection('students').document(usn).update(upd)
        else:
            STUDENTS_DB[usn].update(upd)
        return jsonify({"success":True,"message":"Student updated!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/students/<usn>', methods=['DELETE'])
@api_login_required
def api_delete_student(usn):
    try:
        usn = usn.upper()
        exists = _fs_get_student(usn) if IS_FIREBASE_AVAILABLE else STUDENTS_DB.get(usn)
        if not exists:
            return jsonify({"error":f"Student '{usn}' not found"}), 404
        if IS_FIREBASE_AVAILABLE:
            _db.collection('students').document(usn).delete()
            for d in _db.collection('results').where('usn','==',usn).stream():
                d.reference.delete()
        else:
            del STUDENTS_DB[usn]
            for rid in [k for k,v in RESULTS_DB.items() if v['usn']==usn]:
                del RESULTS_DB[rid]
        return jsonify({"success":True,"message":f"Student {usn} deleted."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =============================================
# RESULTS API
# =============================================

@app.route('/api/results/all')
@api_login_required
def api_all_results():
    try:
        if IS_FIREBASE_AVAILABLE:
            lst = _fs_results()
        else:
            lst = []
            for r in RESULTS_DB.values():
                rc = dict(r)
                st = STUDENTS_DB.get(r['usn'])
                rc['student_name'] = st['name'] if st else 'Unknown'
                lst.append(rc)
        return jsonify({"results": lst, "count": len(lst)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/results', methods=['POST'])
@api_login_required
def api_add_result():
    try:
        d        = request.get_json() or {}
        usn      = d.get('usn','').strip().upper()
        sem      = str(d.get('semester','')).strip()
        subjects = d.get('subjects',[])
        max_per  = int(d.get('max_marks_per_subject', 100))
        if not usn:   return jsonify({"error":"USN required"}), 400
        if not sem:   return jsonify({"error":"Semester required"}), 400
        if not subjects: return jsonify({"error":"Add at least one subject"}), 400
        for s in subjects:
            m = int(s.get('marks', -1))
            if m < 0 or m > max_per:
                return jsonify({"error":f"Invalid marks for {s.get('name','subject')}: 0–{max_per}"}), 400
        st = _fs_get_student(usn) if IS_FIREBASE_AVAILABLE else STUDENTS_DB.get(usn)
        if not st:
            return jsonify({"error":f"Student '{usn}' not found. Add student first."}), 404
        calc = calculate_result(subjects, max_per)
        rid  = f"RES-{usn}-{uuid.uuid4().hex[:8].upper()}"
        rec  = {"result_id":rid,"usn":usn,"semester":sem,"subjects":subjects,
                "total_marks":calc['total'],"maximum_marks":calc['max_total'],
                "percentage":calc['percentage'],"grade":calc['grade'],"status":calc['status'],
                "created_at":datetime.now().isoformat()}
        if IS_FIREBASE_AVAILABLE:
            _db.collection('results').document(rid).set(rec)
        else:
            RESULTS_DB[rid] = rec
        return jsonify({"success":True,"message":f"Result added. Status: {calc['status']}","result":rec}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/results/<result_id>', methods=['PUT'])
@api_login_required
def api_update_result(result_id):
    try:
        d  = request.get_json() or {}
        ex = _fs_get_result(result_id) if IS_FIREBASE_AVAILABLE else RESULTS_DB.get(result_id)
        if not ex:
            return jsonify({"error":f"Result '{result_id}' not found"}), 404
        subjects = d.get('subjects', ex['subjects'])
        sem      = str(d.get('semester', ex['semester'])).strip()
        max_per  = int(d.get('max_marks_per_subject', 100))
        calc     = calculate_result(subjects, max_per)
        upd = {"semester":sem,"subjects":subjects,"total_marks":calc['total'],
               "maximum_marks":calc['max_total'],"percentage":calc['percentage'],
               "grade":calc['grade'],"status":calc['status'],"updated_at":datetime.now().isoformat()}
        if IS_FIREBASE_AVAILABLE:
            _db.collection('results').document(result_id).update(upd)
        else:
            RESULTS_DB[result_id].update(upd)
        return jsonify({"success":True,"message":"Result updated!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/results/<result_id>', methods=['DELETE'])
@api_login_required
def api_delete_result(result_id):
    try:
        ex = _fs_get_result(result_id) if IS_FIREBASE_AVAILABLE else RESULTS_DB.get(result_id)
        if not ex:
            return jsonify({"error":f"Result '{result_id}' not found"}), 404
        if IS_FIREBASE_AVAILABLE:
            _db.collection('results').document(result_id).delete()
        else:
            del RESULTS_DB[result_id]
        return jsonify({"success":True,"message":"Result deleted."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =============================================
# STATS API (Dashboard)
# =============================================

@app.route('/api/stats')
@api_login_required
def api_stats():
    try:
        if IS_FIREBASE_AVAILABLE:
            sl = _fs_students()
            rl = _fs_results()
        else:
            sl = list(STUDENTS_DB.values())
            rl = []
            for r in RESULTS_DB.values():
                rc = dict(r)
                st = STUDENTS_DB.get(r['usn'])
                rc['student_name'] = st['name'] if st else 'Unknown'
                rl.append(rc)
        passed  = sum(1 for r in rl if r.get('status') == 'PASS')
        avg_pct = round(sum(r.get('percentage',0) for r in rl)/len(rl), 2) if rl else 0
        recent_s = sorted(sl, key=lambda x: x.get('created_at',''), reverse=True)[:5]
        recent_r = sorted(rl, key=lambda x: x.get('created_at',''), reverse=True)[:5]
        return jsonify({"total_students":len(sl),"total_results":len(rl),
                        "avg_percentage":avg_pct,"students_passed":passed,
                        "recent_students":recent_s,"recent_results":recent_r})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =============================================
# PUBLIC PORTAL API
# =============================================

@app.route('/api/portal/<usn>')
def api_portal(usn):
    try:
        usn = usn.strip().upper()
        if IS_FIREBASE_AVAILABLE:
            st = _fs_get_student(usn)
            rs = _fs_result_by_usn(usn)
        else:
            st = STUDENTS_DB.get(usn)
            candidates = [r for r in RESULTS_DB.values() if r['usn'] == usn]
            rs = max(candidates, key=lambda r: r.get('created_at','')) if candidates else None
        if not st:
            return jsonify({"error":f"No student found for USN '{usn}'"}), 404
        if not rs:
            return jsonify({"error":f"No result found for USN '{usn}'. Contact your administrator."}), 404
        return jsonify({"student":{k: st[k] for k in ['usn','name','department','semester','academic_year','email'] if k in st},
                        "result": {k: rs[k] for k in ['result_id','semester','subjects','total_marks','maximum_marks','percentage','grade','status','created_at'] if k in rs}})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =============================================
# ERROR HANDLERS
# =============================================

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify({"error":"Not found"}), 404
    return redirect(url_for('home'))

@app.errorhandler(500)
def server_error(e):
    if request.path.startswith('/api/'):
        return jsonify({"error":"Server error"}), 500
    return redirect(url_for('home'))

# =============================================
# ENTRY POINT
# =============================================

if __name__ == '__main__':
    print("\n" + "="*55)
    print("  EduCloud – Student Result Management System")
    print("="*55)
    print(f"  Mode  : {'Firebase Cloud' if IS_FIREBASE_AVAILABLE else 'Local Demo (no Firebase)'}")
    print(f"  Admin : {ADMIN_EMAIL}  /  {ADMIN_PASSWORD}")
    print(f"  URL   : http://localhost:5000")
    print("="*55 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
