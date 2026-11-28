import time

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

from src.ui.style_base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.pipelines.face_pipelines import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipelines import get_voice_embedding
from src.database.db import (
    get_all_students, create_student, create_subject,
    get_student_subjects, get_student_attendance,
    unenroll_student_to_subject, get_student_marks,
)

from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card

# Is percentage se kam attendance par early warning dikhegi
ATTENDANCE_THRESHOLD = 75

# Is percentage se kam marks = Fail
PASS_PERCENT = 40

# Marks bands (red = worst, green = best)
BANDS = [
    {"name": "Fail", "low": 0, "high": 40, "color": "#ef4444", "bg": "#fee2e2", "fg": "#b91c1c", "icon": "🔴",
     "tip": "You need to focus here. Revise the basic concepts, solve simple practice questions daily, "
            "and ask your teacher for extra help or doubt sessions."},
    {"name": "Average", "low": 40, "high": 60, "color": "#f97316", "bg": "#ffedd5", "fg": "#c2410c", "icon": "🟠",
     "tip": "You can do better with steady effort. Revise regularly, solve previous year papers, "
            "and clear your doubts in class."},
    {"name": "Good", "low": 60, "high": 80, "color": "#3b82f6", "bg": "#dbeafe", "fg": "#1d4ed8", "icon": "🔵",
     "tip": "Good work! Try advanced problems and timed tests to improve accuracy and reach the top band."},
    {"name": "Excellent", "low": 80, "high": 101, "color": "#22c55e", "bg": "#dcfce7", "fg": "#15803d", "icon": "🟢",
     "tip": "Excellent performance, well done! Keep it up, and try challenge problems or help your classmates."},
]
BAND_DOMAIN = [b["name"] for b in BANDS]
BAND_RANGE = [b["color"] for b in BANDS]


def get_band(pct):
    for b in BANDS:
        if b["low"] <= pct < b["high"]:
            return b
    return BANDS[-1]


# -----------------------------------------
# Profile popup
# -----------------------------------------
@st.dialog("My Profile")
def profile_dialog(student_data, attendance_pct, marks_pct):
    st.subheader(student_data['name'])
    st.caption(f"Student ID: {student_data['student_id']}")

    face_ok = bool(student_data.get('face_embedding'))
    voice_ok = bool(student_data.get('voice_embedding'))
    st.write(f"Face ID: {'✅ Enrolled' if face_ok else '❌ Not enrolled'}")
    st.write(f"Voice ID: {'✅ Enrolled' if voice_ok else '❌ Not enrolled'}")

    st.divider()
    m1, m2 = st.columns(2)
    m1.metric("Overall Attendance", f"{attendance_pct:.0f}%" if attendance_pct is not None else "N/A")
    m2.metric("Overall Marks", f"{marks_pct:.1f}%" if marks_pct is not None else "N/A")

    if attendance_pct is not None and attendance_pct < ATTENDANCE_THRESHOLD:
        st.warning(f"Your overall attendance is below {ATTENDANCE_THRESHOLD}%.")
    if marks_pct is not None and marks_pct < PASS_PERCENT:
        st.error(f"Your overall marks are below {PASS_PERCENT}%.")


# -----------------------------------------
# Attendance tab (graphs)
# -----------------------------------------
def show_attendance_tab(subjects, stats_map, logs):
    st.subheader("Attendance Overview")

    if not subjects or not logs:
        st.info("No attendance has been recorded yet.")
        return

    rows = []
    for sub_node in subjects:
        s = sub_node['subjects']
        stt = stats_map.get(s['subject_id'], {"total": 0, "attended": 0})
        pct = (stt['attended'] / stt['total'] * 100) if stt['total'] else 0
        rows.append({
            "Subject": s['name'],
            "Attendance": round(pct, 1),
            "Status": "Below 75%" if pct < ATTENDANCE_THRESHOLD else "OK",
        })
    df = pd.DataFrame(rows)

    bars = alt.Chart(df).mark_bar().encode(
        x=alt.X('Subject:N', title=None),
        y=alt.Y('Attendance:Q', scale=alt.Scale(domain=[0, 100]), title='Attendance %'),
        color=alt.Color(
            'Status:N',
            scale=alt.Scale(domain=['Below 75%', 'OK'], range=['#ef4444', '#22c55e']),
            legend=None,
        ),
        tooltip=['Subject', 'Attendance'],
    )
    line = alt.Chart(pd.DataFrame({'y': [ATTENDANCE_THRESHOLD]})).mark_rule(
        strokeDash=[6, 4], color='#6366f1'
    ).encode(y='y:Q')

    st.altair_chart(bars + line, width='stretch')
    st.caption(f"Green = OK, Red = below {ATTENDANCE_THRESHOLD}%. Dotted line = minimum required.")

    st.write("**Attendance trend**")
    try:
        trend = pd.DataFrame([
            {"Date": pd.to_datetime(l['timestamp']).date(), "Present": 1 if l.get('is_present') else 0}
            for l in logs if l.get('timestamp')
        ])
        if trend.empty:
            st.info("Not enough data for a trend yet.")
        else:
            daily = trend.groupby("Date")["Present"].agg(["sum", "count"]).sort_index()
            daily["Attendance %"] = daily["sum"].cumsum() / daily["count"].cumsum() * 100
            st.line_chart(daily[["Attendance %"]])
    except Exception:
        st.info("Trend could not be generated.")


# -----------------------------------------
# Marks tab (all teachers' marks + overall result)
# -----------------------------------------
def build_marks_df(marks):
    rows = []
    for m in marks:
        mx = float(m.get('max_marks') or 100)
        obt = float(m['marks_obtained'])
        pct = obt / mx * 100
        sub = m.get('subjects') or {}

        try:
            dt = pd.to_datetime(m.get('created_at'))
        except Exception:
            dt = pd.NaT

        rows.append({
            "Subject": sub.get('name', 'Unknown'),
            "Exam": m.get('exam_name', '-'),
            "Obtained": obt,
            "Max": mx,
            "Percentage": round(pct, 1),
            "Band": get_band(pct)['name'],
            "Result": "✅ Pass" if pct >= PASS_PERCENT else "❌ Fail",
            "_dt": dt,
            "Added On": dt.strftime('%d %b %Y, %I:%M %p') if pd.notna(dt) else '-',
        })
    return pd.DataFrame(rows)


def show_marks_tab(marks):
    st.subheader("Marks & Results")

    if not marks:
        st.info("No marks have been uploaded by your teachers yet.")
        return

    df = build_marks_df(marks)

    # ---------- Overall result ----------
    total_obt = df['Obtained'].sum()
    total_max = df['Max'].sum()
    overall = total_obt / total_max * 100
    passed = overall >= PASS_PERCENT
    overall_band = get_band(overall)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Percentage", f"{overall:.1f}%")
    m2.metric("Total Marks", f"{total_obt:g}/{total_max:g}")
    m3.metric("Exams Given", len(df))
    m4.metric("Result", "PASS ✅" if passed else "FAIL ❌")

    if passed:
        st.success(f"{overall_band['icon']} Result: PASS with {overall:.1f}% ({overall_band['name']})")
    else:
        st.error(f"{overall_band['icon']} Result: FAIL. Your overall percentage is {overall:.1f}% "
                 f"(minimum required: {PASS_PERCENT}%)")

    # ---------- Subject-wise ----------
    subj = (
        df.groupby('Subject')
        .agg(Obtained=('Obtained', 'sum'), Max=('Max', 'sum'), Exams=('Exam', 'count'))
        .reset_index()
    )
    subj['Percentage'] = (subj['Obtained'] / subj['Max'] * 100).round(1)
    subj['Band'] = subj['Percentage'].apply(lambda p: get_band(p)['name'])
    subj['Result'] = subj['Percentage'].apply(lambda p: "✅ Pass" if p >= PASS_PERCENT else "❌ Fail")

    weak = subj[subj['Percentage'] < PASS_PERCENT]['Subject'].tolist()
    if weak:
        st.warning("Subjects below 40%: " + ", ".join(weak))

    st.divider()
    st.write("**Subject-wise performance**")

    bars = alt.Chart(subj).mark_bar().encode(
        x=alt.X('Subject:N', title=None),
        y=alt.Y('Percentage:Q', scale=alt.Scale(domain=[0, 100]), title='Marks %'),
        color=alt.Color('Band:N', scale=alt.Scale(domain=BAND_DOMAIN, range=BAND_RANGE),
                        legend=alt.Legend(title='Performance')),
        tooltip=['Subject', 'Percentage', 'Band', 'Exams'],
    )
    line = alt.Chart(pd.DataFrame({'y': [PASS_PERCENT]})).mark_rule(
        strokeDash=[6, 4], color='#6366f1'
    ).encode(y='y:Q')
    st.altair_chart(bars + line, width='stretch')
    st.caption(f"Red = below 40%, Orange = 40-60%, Blue = 60-80%, Green = 80-100%. Dotted line = pass mark ({PASS_PERCENT}%).")

    subj_table = subj[['Subject', 'Exams', 'Obtained', 'Max', 'Percentage', 'Result']]

    def colour_subject_row(row):
        b = get_band(row['Percentage'])
        return [f"background-color: {b['bg']}; color: {b['fg']}"] * len(row)

    st.dataframe(
        subj_table.style.apply(colour_subject_row, axis=1)
        .format({'Percentage': '{:.1f}%', 'Obtained': '{:g}', 'Max': '{:g}'}),
        width='stretch', hide_index=True,
    )

    # ---------- Every exam (all teachers, in order of upload) ----------
    st.divider()
    st.write("**All your marks (latest first)**")

    exam_table = df.sort_values('_dt', ascending=False)
    exam_table = exam_table.assign(Marks=exam_table['Obtained'].map('{:g}'.format) + "/" + exam_table['Max'].map('{:g}'.format))
    exam_table = exam_table[['Added On', 'Subject', 'Exam', 'Marks', 'Percentage', 'Result']]

    def colour_exam_row(row):
        b = get_band(row['Percentage'])
        return [f"background-color: {b['bg']}; color: {b['fg']}"] * len(row)

    st.dataframe(
        exam_table.style.apply(colour_exam_row, axis=1).format({'Percentage': '{:.1f}%'}),
        width='stretch', hide_index=True,
    )

    st.write("**Exam-wise graph (oldest to latest)**")
    chart_df = df.sort_values('_dt').reset_index(drop=True)
    chart_df['Label'] = [f"{i+1}. {r['Subject']} - {r['Exam']}" for i, r in chart_df.iterrows()]

    exam_chart = alt.Chart(chart_df).mark_bar().encode(
        x=alt.X('Label:N', sort=None, title=None, axis=alt.Axis(labelAngle=-30)),
        y=alt.Y('Percentage:Q', scale=alt.Scale(domain=[0, 100]), title='Marks %'),
        color=alt.Color('Band:N', scale=alt.Scale(domain=BAND_DOMAIN, range=BAND_RANGE), legend=None),
        tooltip=['Subject', 'Exam', 'Percentage', 'Band'],
    )
    st.altair_chart(exam_chart + line, width='stretch')

    # ---------- Suggestions ----------
    st.divider()
    st.write("**Suggestions for you**")
    st.info(f"{overall_band['icon']} Overall: {overall_band['tip']}")

    for _, r in subj.sort_values('Percentage').iterrows():
        b = get_band(r['Percentage'])
        st.markdown(f"{b['icon']} **{r['Subject']}** ({r['Percentage']:.1f}%, {b['name']}): {b['tip']}")


def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"Welcome, {student_data['name']} ")
        if st.button("Logout", type='secondary', key='logoutbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data
            st.rerun()

    st.space()

    # ---- Saara data pehle load ----
    with st.spinner('Loading your dashboard..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)
        try:
            marks = get_student_marks(student_id)
        except Exception:
            marks = []  # marks table na ho ya error aaye to app crash na ho

    stats_map = {}
    for log in logs:
        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = {"total": 0, "attended": 0}

        stats_map[sid]['total'] += 1

        if log.get('is_present'):
            stats_map[sid]['attended'] += 1

    # overall attendance aur marks (profile ke liye)
    total_all = sum(v['total'] for v in stats_map.values())
    attended_all = sum(v['attended'] for v in stats_map.values())
    attendance_pct = (attended_all / total_all * 100) if total_all else None

    marks_pct = None
    if marks:
        mdf = build_marks_df(marks)
        marks_pct = mdf['Obtained'].sum() / mdf['Max'].sum() * 100

    c1, c2 = st.columns(2)
    with c1:
        st.header('Your Dashboard')
    with c2:
        b1, b2 = st.columns(2)
        with b1:
            if st.button('Enroll in Subject', type='primary', width='stretch'):
                enroll_dialog()
        with b2:
            if st.button('My Profile', type='secondary', width='stretch', key='profilebtn'):
                profile_dialog(student_data, attendance_pct, marks_pct)

    st.divider()

    # ---- Early warning banner (75% se kam attendance wale subjects) ----
    low_subjects = []
    for sub_node in subjects:
        s = sub_node['subjects']
        st_ = stats_map.get(s['subject_id'], {"total": 0, "attended": 0})
        if st_['total'] > 0:
            pct = st_['attended'] / st_['total'] * 100
            if pct < ATTENDANCE_THRESHOLD:
                low_subjects.append(f"**{s['name']}** ({pct:.0f}%)")

    if low_subjects:
        st.error(
            f"⚠️ **Early Warning:** Your attendance is below {ATTENDANCE_THRESHOLD}% in: "
            + ", ".join(low_subjects)
        )

    tab_subjects, tab_attendance, tab_marks = st.tabs(
        ["📚 My Subjects", "📊 Attendance", "📝 Marks & Results"]
    )

    # ---------------- Tab 1: Subjects ----------------
    with tab_subjects:
        st.header('Your Enrolled Subjects')

        if not subjects:
            st.info("You are not enrolled in any subject yet. Use 'Enroll in Subject' to join one.")

        cols = st.columns(2)
        for i, sub_node in enumerate(subjects):
            sub = sub_node['subjects']
            sid = sub['subject_id']

            stats = stats_map.get(sid, {"total": 0, "attended": 0})

            # sid, sub_name aur stats ko default argument me bind kiya hai
            # taaki har card apne hi subject ke liye kaam kare
            def unenroll_button(sid=sid, sub_name=sub['name'], stats=stats):
                # ---- Per-subject early warning ----
                total, attended = stats['total'], stats['attended']
                if total > 0:
                    pct = attended / total * 100
                    if pct < ATTENDANCE_THRESHOLD:
                        needed = max(0, 3 * total - 4 * attended)  # 75% tak pahunchne ke liye classes
                        st.warning(
                            f"⚠️ Your attendance is {pct:.0f}% (minimum required: {ATTENDANCE_THRESHOLD}%). "
                            f"You need to attend the next {needed} class(es) in a row to reach {ATTENDANCE_THRESHOLD}%."
                        )

                if st.button(
                    "Unenroll from this course",
                    type='tertiary',
                    width='stretch',
                    icon=':material/delete_forever:',
                    key=f"unenroll_{sid}",  # unique key -> duplicate ID error fix
                ):
                    unenroll_student_to_subject(student_id, sid)
                    st.toast(f"Unenrolled from {sub_name} successfully!")
                    st.rerun()

            with cols[i % 2]:
                subject_card(
                    name=sub['name'],
                    code=sub['subject_code'],
                    section=sub['section'],
                    stats=[
                        ('📅', 'Total', stats['total']),
                        ('✅', 'Attended', stats['attended']),
                    ],
                    footer_callback=unenroll_button
                )

    # ---------------- Tab 2: Attendance graphs ----------------
    with tab_attendance:
        show_attendance_tab(subjects, stats_map, logs)

    # ---------------- Tab 3: Marks & overall result ----------------
    with tab_marks:
        show_marks_tab(marks)

    footer_dashboard()


def student_screen():

    style_background_dashboard()
    style_base_layout()

    if "student_data" in st.session_state:
        student_dashboard()
        return

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using FaceID', text_alignment='center')
    st.space()
    st.space()

    show_registration = False
    photo_source = st.camera_input("Position your face in the center")

    if photo_source:
        img = np.array(Image.open(photo_source))

        with st.spinner('AI is scanning..'):
            detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:
                st.warning('Face not found!')
            elif num_faces > 1:
                st.warning('Multiple faces found')
            else:
                if detected:
                    student_id = list(detected.keys())[0]
                    all_students = get_all_students()
                    student = next((s for s in all_students if s['student_id'] == student_id), None)

                    if student:
                        st.session_state.is_logged_in = True
                        st.session_state.user_role = 'student'
                        st.session_state.student_data = student
                        st.toast(f"Welcome Back {student['name']}")
                        time.sleep(1)
                        st.rerun()
                else:
                    st.info('Face not recognized! You might be a new student!')
                    show_registration = True
    if show_registration:
        with st.container(border=True):
            st.header('Register new Profile')
            new_name = st.text_input("Enter your name", placeholder='E.g. Hamza Rizvi')

            st.subheader('Optional : Voice Enrollment')
            st.info("Enroll your for voice only attendance")

            audio_data = None

            try:
                audio_data = st.audio_input('Record a short phrase like I am present, My name is Akash.')
            except Exception:
                st.error('Audio Data failed!')

            if st.button('Create Account', type='primary'):
                if new_name:
                    with st.spinner('Creating profile..'):
                        img = np.array(Image.open(photo_source))
                        encodings = get_face_embeddings(img)
                        if encodings:
                            face_emb = encodings[0].tolist()

                            voice_emb = None
                            if audio_data:
                                voice_emb = get_voice_embedding(audio_data.read())

                            response_data = create_student(new_name, face_embedding=face_emb, voice_embedding=voice_emb)

                            if response_data:
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'
                                st.session_state.student_data = response_data[0]
                                st.toast(f'Profile Created! Hi {new_name}!')
                                time.sleep(1)
                                st.rerun()
                        else:
                            st.error('Couldnt capture your facial features for registration')

                else:
                    st.warning('Please enter your name!')

    footer_dashboard()


@st.dialog("Create New Subject")
def create_subject_dialog(teacher_id):
    st.write("Enter the details of new subject")
    sub_id = st.text_input("Subject Code", placeholder="CS101")
    sub_name = st.text_input("Subject Name", placeholder="Introduction to Computer Science")
    sub_section = st.text_input("Section", placeholder="A")

    if st.button("Create Subject Now", type="primary", width="stretch"):
        if sub_id and sub_name and sub_section:
            try:
                create_subject(sub_id, sub_name, sub_section, teacher_id)
                st.toast("Subject Created Succesfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {str(e)}")
        else:
            st.warning("Please fill all the fields")