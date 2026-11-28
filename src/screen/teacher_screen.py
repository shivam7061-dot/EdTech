import time
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st

from src.ui.style_base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.components.subject_card import subject_card
from src.database.db import (
    check_teacher_exists, create_teacher, teacher_login,
    get_teacher_subjects, get_attendance_for_teacher,
    add_marks, get_teacher_marks, delete_marks_entry,
)
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog

from src.pipelines.face_pipelines import predict_attendance
from src.components.dialog_attendance_results import attendance_result_dialog

from src.database.config import supabase

from src.components.dialog_voice_attendance import voice_attendance_dialog

# Is percentage se kam attendance wale students red highlight honge
ATTENDANCE_THRESHOLD = 75

# Marks bands: (label, min %, max %, row colour, text colour, suggestion)
MARKS_BANDS = [
    ("Fail (below 40%)", 0, 40, "#fee2e2", "#b91c1c",
     "🔴 Needs immediate attention. Arrange extra classes or one-to-one doubt sessions, "
     "revise the basic concepts, give simple practice sets, and talk to the student (and parents) about the plan."),
    ("Average (40-60%)", 40, 60, "#ffedd5", "#c2410c",
     "🟠 Can improve with steady effort. Encourage regular revision, solving previous papers, "
     "and asking doubts in class. A little more practice can move them to the next level."),
    ("Good (60-80%)", 60, 80, "#dbeafe", "#1d4ed8",
     "🔵 Good work. Suggest advanced problems and time-bound tests to polish accuracy, "
     "and encourage them to aim for the top band."),
    ("Excellent (80-100%)", 80, 101, "#dcfce7", "#15803d",
     "🟢 Excellent performance! Appreciate their hard work, and encourage them to help peers "
     "and try challenge problems to keep growing."),
]


def get_marks_band(pct):
    for label, low, high, bg, fg, _ in MARKS_BANDS:
        if low <= pct < high:
            return label
    return MARKS_BANDS[-1][0]


def teacher_screen():

    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type == "login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()


def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"Welcome, {teacher_data['name']} ")
        if st.button("Logout", type='secondary', key='logoutbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.teacher_data
            st.rerun()

    st.space()

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'
    tab1, tab2, tab3, tab4 = st.columns(4)

    with tab1:
        type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "tertiary"
        if st.button('Take Attendance', type=type1, width='stretch', icon=':material/ar_on_you:'):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()

    with tab2:
        type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"
        if st.button('Manage Subjects', type=type2, width='stretch', icon=':material/book_ribbon:'):
            st.session_state.current_teacher_tab = 'manage_subjects'
            st.rerun()

    with tab3:
        type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "tertiary"
        if st.button('Attendance Records', type=type3, width='stretch', icon=':material/cards_stack:'):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    with tab4:
        type4 = "primary" if st.session_state.current_teacher_tab == 'marks' else "tertiary"
        if st.button('Marks', type=type4, width='stretch', icon=':material/grade:'):
            st.session_state.current_teacher_tab = 'marks'
            st.rerun()

    st.divider()

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()
    if st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()
    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()
    if st.session_state.current_teacher_tab == "marks":
        teacher_tab_marks()

    footer_dashboard()


def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data['teacher_id']
    st.header('Take AI Attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.warning('You havent created any subjects yet! Please create one to begin!')
        return

    subject_options = {f"{s['name']} - {s['subject_code']}": s['subject_id'] for s in subjects}

    col1, col2 = st.columns([3, 1], vertical_alignment='bottom')

    with col1:
        selected_subject_label = st.selectbox('Select Subject', options=list(subject_options.keys()))

    with col2:
        if st.button('Add Photos', type='primary', icon=':material/photo_prints:', width='stretch'):
            add_photos_dialog()

    selected_subject_id = subject_options[selected_subject_label]

    st.divider()

    if st.session_state.attendance_images:
        st.header('Added Photos')
        gallery_cols = st.columns(4)

        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 4]:
                st.image(img, width='stretch', caption=f'Photo {idx+1}')
    has_photos = bool(st.session_state.attendance_images)
    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button('Clear all photos', width='stretch', type='tertiary', icon=':material/delete:', disabled=not has_photos):
            st.session_state.attendance_images = []
            st.rerun()

    with c2:

        if st.button('Run Face Analysis', width='stretch', type='secondary', icon=':material/analytics:', disabled=not has_photos):
            with st.spinner('Deep scanning classroom photos...'):
                all_detected_ids = {}

                for idx, img in enumerate(st.session_state.attendance_images):
                    img_np = np.array(img.convert('RGB'))
                    detected, _, _ = predict_attendance(img_np)

                    if detected:
                        for sid in detected.keys():
                            student_id = int(sid)

                            all_detected_ids.setdefault(student_id, []).append(f"Photo {idx+1}")

                enrolled_res = supabase.table('subject_students').select("*, students(*)").eq('subject_id', selected_subject_id).execute()
                enrolled_students = enrolled_res.data

                if not enrolled_students:
                    st.warning('No students enrolled in this course')
                else:

                    results, attendance_to_log = [], []

                    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

                    for node in enrolled_students:
                        student = node['students']
                        sources = all_detected_ids.get(int(student['student_id']), [])
                        is_present = len(sources) > 0

                        results.append({
                            "Name": student['name'],
                            "ID": student['student_id'],
                            "Source": ", ".join(sources) if is_present else "-",
                            "Status": "✅ Present" if is_present else "❌ Absent"
                        })

                        attendance_to_log.append({
                            'student_id': student['student_id'],
                            'subject_id': selected_subject_id,
                            'timestamp': current_timestamp,
                            'is_present': bool(is_present)
                        })

                    attendance_result_dialog(pd.DataFrame(results), attendance_to_log)

    with c3:
        if st.button('Use Voice Attendance', type='primary', width='stretch', icon=':material/mic:'):
            voice_attendance_dialog(selected_subject_id)


def teacher_tab_manage_subjects():
    teacher_id = st.session_state.teacher_data['teacher_id']
    col1, col2 = st.columns(2)
    with col1:
        st.header('Manage Subjects', width='stretch')

    with col2:
        if st.button('Create New Subject', width='stretch'):
            create_subject_dialog(teacher_id)

    # LIST all SUBJECTS
    subjects = get_teacher_subjects(teacher_id)
    if subjects:
        for sub in subjects:
            stats = [
                ("🫂", "Students", sub['total_students']),
                ("🕰️", "Classes", sub['total_classes']),
            ]

            def share_btn(sub=sub):
                if st.button(
                    f"Share Code: {sub['name']}",
                    key=f"share_{sub['subject_code']}",
                    icon=":material/share:",
                ):
                    share_subject_dialog(sub['name'], sub['subject_code'])
                st.space()

            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=stats,
                footer_callback=share_btn
            )
    else:
        st.info("NO SUBJECTS FOUND. CREATE ONE ABOVE")


def teacher_tab_attendance_records():
    st.header('Attendance Records')

    teacher_id = st.session_state.teacher_data['teacher_id']

    records = get_attendance_for_teacher(teacher_id)

    if not records:
        st.info("No attendance records yet.")
        return

    data = []

    for r in records:
        ts = r.get('timestamp')

        data.append({
            "ts_group": ts.split(".")[0] if ts else None,
            "Time": datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%M %p") if ts else "N/A",
            "Subject": r['subjects']['name'],
            "Subject Code": r['subjects']['subject_code'],
            "subject_id": r['subject_id'],
            "student_id": r['student_id'],
            "is_present": bool(r.get('is_present', False))
        })

    df = pd.DataFrame(data)

    # ---------- Class-wise summary ----------
    summary = (
        df.groupby(['ts_group', 'Time', 'Subject', 'Subject Code'])
        .agg(
            Present_Count=('is_present', 'sum'),
            Total_Count=('is_present', 'count')
        ).reset_index()
    )

    summary['Attendance Stats'] = (
        "✅ " + summary['Present_Count'].astype(str) + " /"
        + summary['Total_Count'].astype(str) + ' Students'
    )

    display_df = (
        summary.sort_values(by='ts_group', ascending=False)
        [['Time', 'Subject', 'Subject Code', 'Attendance Stats']]
    )

    st.dataframe(display_df, width='stretch', hide_index=True)

    # ---------- Student-wise attendance (75% se kam = red) ----------
    st.divider()
    st.subheader('Student-wise Attendance')

    subject_map = {"All Subjects": None}
    for _, row in df[['Subject', 'Subject Code', 'subject_id']].drop_duplicates().iterrows():
        subject_map[f"{row['Subject']} - {row['Subject Code']}"] = row['subject_id']

    selected_label = st.selectbox('Filter by subject', options=list(subject_map.keys()), key='record_subject_filter')
    selected_sid = subject_map[selected_label]

    student_logs = df if selected_sid is None else df[df['subject_id'] == selected_sid]

    per_student = (
        student_logs.groupby('student_id')
        .agg(Attended=('is_present', 'sum'), Total=('is_present', 'count'))
        .reset_index()
    )
    per_student['Attendance %'] = (per_student['Attended'] / per_student['Total'] * 100).round(1)

    students_res = supabase.table('students').select('student_id, name').execute()
    name_map = {s['student_id']: s['name'] for s in students_res.data}
    per_student['Name'] = per_student['student_id'].map(name_map).fillna('Unknown')

    per_student['Status'] = per_student['Attendance %'].apply(
        lambda p: "⚠️ Low" if p < ATTENDANCE_THRESHOLD else "✅ OK"
    )

    per_student = per_student.sort_values('Attendance %', ascending=True)
    student_table = per_student[['Name', 'student_id', 'Attended', 'Total', 'Attendance %', 'Status']]
    student_table = student_table.rename(columns={'student_id': 'ID'})

    low_count = int((per_student['Attendance %'] < ATTENDANCE_THRESHOLD).sum())
    if low_count:
        st.error(f"⚠️ {low_count} student(s) have attendance below {ATTENDANCE_THRESHOLD}%")
    else:
        st.success(f"All students are above {ATTENDANCE_THRESHOLD}% attendance")

    def highlight_low(row):
        if row['Attendance %'] < ATTENDANCE_THRESHOLD:
            return ['background-color: #fee2e2; color: #b91c1c; font-weight: 600'] * len(row)
        return [''] * len(row)

    styled = (
        student_table.style
        .apply(highlight_low, axis=1)
        .format({'Attendance %': '{:.1f}%'})
    )

    st.dataframe(styled, width='stretch', hide_index=True)


# ---------------------------------------------------
# MARKS TAB (optional feature)
# ---------------------------------------------------
def teacher_tab_marks():
    teacher_id = st.session_state.teacher_data['teacher_id']
    st.header('Marks & Performance')

    subjects = get_teacher_subjects(teacher_id)
    if not subjects:
        st.warning('You havent created any subjects yet! Please create one to begin!')
        return

    subject_options = {f"{s['name']} - {s['subject_code']}": s['subject_id'] for s in subjects}

    # ---------- 1. Add marks (optional) ----------
    with st.expander("➕ Add Marks (optional)", expanded=False):
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            label = st.selectbox('Subject', options=list(subject_options.keys()), key='marks_subject')
        with c2:
            exam_name = st.text_input('Exam name', placeholder='e.g. Mid Term', key='marks_exam_name')
        with c3:
            max_marks = st.number_input('Maximum marks', min_value=1.0, value=100.0, step=1.0, key='marks_max')

        sid = subject_options[label]

        enrolled = (
            supabase.table('subject_students')
            .select("student_id, students(name)")
            .eq('subject_id', sid)
            .execute()
            .data
        )

        if not enrolled:
            st.info("No students enrolled in this subject yet.")
        else:
            base_df = pd.DataFrame({
                "Name": [e['students']['name'] for e in enrolled],
                "ID": [e['student_id'] for e in enrolled],
                "Marks Obtained": pd.Series([float('nan')] * len(enrolled), dtype='float64'),
            })

            ver = st.session_state.setdefault('marks_ver', 0)

            st.caption("Fill marks for the students you want. Students left blank are skipped.")
            edited = st.data_editor(
                base_df,
                key=f"marks_editor_{sid}_{ver}",
                hide_index=True,
                width='stretch',
                disabled=["Name", "ID"],
                column_config={
                    "Marks Obtained": st.column_config.NumberColumn(
                        "Marks Obtained", min_value=0.0, max_value=float(max_marks), step=0.5
                    )
                },
            )

            if st.button('Save Marks', type='primary', icon=':material/save:', key='save_marks_btn'):
                if not exam_name.strip():
                    st.warning('Please enter the exam name.')
                else:
                    filled = edited[edited['Marks Obtained'].notna()]
                    if filled.empty:
                        st.warning('Please enter marks for at least one student.')
                    elif (filled['Marks Obtained'] > max_marks).any():
                        st.error('Some marks are greater than the maximum marks.')
                    else:
                        records = [
                            {
                                'student_id': int(row['ID']),
                                'subject_id': int(sid),
                                'exam_name': exam_name.strip(),
                                'marks_obtained': float(row['Marks Obtained']),
                                'max_marks': float(max_marks),
                            }
                            for _, row in filled.iterrows()
                        ]
                        try:
                            add_marks(records)
                            st.session_state.marks_ver += 1  # editor ko khali karne ke liye
                            st.toast(f"Saved marks for {len(records)} student(s)!")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Could not save marks: {e}")

    # ---------- 2. View marks ----------
    marks = get_teacher_marks(teacher_id)

    if not marks:
        st.info("No marks added yet. Adding marks is optional. Use the 'Add Marks' section above whenever you want.")
        return

    rows = []
    for m in marks:
        max_m = float(m['max_marks']) if m.get('max_marks') else 100.0
        pct = float(m['marks_obtained']) / max_m * 100
        rows.append({
            "mark_id": m['mark_id'],
            "Student": (m.get('students') or {}).get('name', 'Unknown'),
            "ID": m['student_id'],
            "Subject": m['subjects']['name'],
            "Exam": m['exam_name'],
            "Marks": f"{m['marks_obtained']:g}/{max_m:g}",
            "Percentage": round(pct, 1),
            "Band": get_marks_band(pct),
        })

    mdf = pd.DataFrame(rows)

    st.divider()
    filter_options = ["All Subjects"] + sorted(mdf['Subject'].unique().tolist())
    view_subject = st.selectbox('View marks of', options=filter_options, key='marks_view_filter')
    if view_subject != "All Subjects":
        mdf = mdf[mdf['Subject'] == view_subject]

    if mdf.empty:
        st.info("No marks for this subject yet.")
        return

    # ---------- Red list (below 40%) ----------
    st.subheader('🔴 Red List (below 40%)')
    fail_df = mdf[mdf['Percentage'] < 40].sort_values('Percentage')

    if fail_df.empty:
        st.success("No student is below 40%. 🎉")
    else:
        st.error(f"{len(fail_df)} result(s) below 40%")
        red_table = fail_df[['Student', 'ID', 'Subject', 'Exam', 'Marks', 'Percentage']]

        def red_rows(row):
            return ['background-color: #fee2e2; color: #b91c1c; font-weight: 600'] * len(row)

        st.dataframe(
            red_table.style.apply(red_rows, axis=1).format({'Percentage': '{:.1f}%'}),
            width='stretch', hide_index=True,
        )

    # ---------- All marks (colour coded) ----------
    st.divider()
    st.subheader('All Marks')

    band_colors = {b[0]: (b[3], b[4]) for b in MARKS_BANDS}

    def colour_rows(row):
        bg, fg = band_colors[row['Band']]
        return [f'background-color: {bg}; color: {fg}'] * len(row)

    all_table = mdf[['Student', 'ID', 'Subject', 'Exam', 'Marks', 'Percentage', 'Band']].sort_values('Percentage')
    st.dataframe(
        all_table.style.apply(colour_rows, axis=1).format({'Percentage': '{:.1f}%'}),
        width='stretch', hide_index=True,
    )

    # ---------- Suggestions by band ----------
    st.divider()
    st.subheader('Suggestions')

    for label, low, high, bg, fg, suggestion in MARKS_BANDS:
        group = mdf[mdf['Band'] == label]
        with st.expander(f"{label}: {len(group)} result(s)", expanded=(low == 0 and len(group) > 0)):
            st.write(suggestion)
            if group.empty:
                st.caption("No students in this band.")
            else:
                st.dataframe(
                    group[['Student', 'Subject', 'Exam', 'Marks', 'Percentage']]
                    .sort_values('Percentage')
                    .style.format({'Percentage': '{:.1f}%'}),
                    width='stretch', hide_index=True,
                )

    # ---------- Delete an entry ----------
    with st.expander("🗑️ Delete a marks entry"):
        entry_map = {
            f"{r['Student']} | {r['Subject']} | {r['Exam']} | {r['Marks']}": r['mark_id']
            for _, r in mdf.iterrows()
        }
        chosen = st.selectbox('Select entry', options=list(entry_map.keys()), key='delete_mark_select')
        if st.button('Delete entry', type='secondary', icon=':material/delete:', key='delete_mark_btn'):
            delete_marks_entry(int(entry_map[chosen]))
            st.toast('Entry deleted')
            st.rerun()


def login_teacher(username, password):
    if not username or not password:
        return False

    teacher = teacher_login(username, password)

    if teacher:
        st.session_state.user_role = 'teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True

    return False


def teacher_screen_login():
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using password', text_alignment='center')
    st.space()
    st.space()

    teacher_username = st.text_input("Enter username", placeholder='ananyaroy')

    teacher_pass = st.text_input("Enter password", type='password', placeholder="Enter password")

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:
        if st.button('Login', icon=':material/passkey:', shortcut='control+enter', width='stretch'):
            if login_teacher(teacher_username, teacher_pass):
                st.toast("welcome back!", icon="👋")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid username and password combo")

    with btnc2:
        if st.button('Register Instead', type="primary", icon=':material/passkey:', width='stretch'):
            st.session_state.teacher_login_type = 'register'

    footer_dashboard()


def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    if not teacher_username or not teacher_name or not teacher_pass:
        return False, "All Fields are required!"
    if check_teacher_exists(teacher_username):
        return False, "Username already taken"
    if teacher_pass != teacher_pass_confirm:
        return False, "Password doesn't match"

    try:
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Sucessfully Created! Login Now"
    except Exception as e:
        return False, "Unexpected Error!"


def teacher_screen_register():
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Register your teacher profile')

    st.space()
    st.space()

    teacher_username = st.text_input("Enter username", placeholder='ananyaroy')

    teacher_name = st.text_input("Enter name", placeholder='Ananya Roy')

    teacher_pass = st.text_input("Enter password", type='password', placeholder="Enter password")

    teacher_pass_confirm = st.text_input("Confirm your password", type='password', placeholder="Enter password")

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:
        if st.button('Register now', icon=':material/passkey:', shortcut='control+enter', width='stretch'):
            success, message = register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm)
            if success:
                st.success(message)
                time.sleep(2)
                st.session_state.teacher_login_type = "login"
                st.rerun()
            else:
                st.error(message)

    with btnc2:
        if st.button('Login Instead', type="primary", icon=':material/passkey:', width='stretch'):
            st.session_state.teacher_login_type = 'login'

    footer_dashboard()