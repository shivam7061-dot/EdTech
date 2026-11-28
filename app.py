import streamlit as st
from src.screen.home_screen import home_screen
from src.screen.student_screen import student_screen   
from src.screen.teacher_screen import teacher_screen 
from src.components.dialog_auto_enroll import auto_enroll_dialog  


def main():
    st.set_page_config(
        page_title='EDTech - student Attendance & performance insight dashboard',
        page_icon="https://cdn-icons-png.flaticon.com/128/9371/9371255.png"
    )
    if "login_type" not in st.session_state:
        st.session_state["login_type"] = None

    # match st.session_state["login_type"]:
    #     case "teacher":
    #         teacher_screen()  
    #     case "student":
    #         student_screen()        
    #     case None:
    #         home_screen()


    # join_code=st.query_params.get('join-code')
    url_join_code = st.query_params.get("join-code")

    if url_join_code:

        st.session_state["pending_join_code"] = url_join_code

    join_code = st.session_state.get("pending_join_code")

    if join_code:
        if st.session_state.login_type!='student':
            st.session_state.login_type='student'
            st.rerun()
        if(
             st.session_state.get('is_logged_in') and st.session_state.get('user_role')==
        'student'
        ):
            auto_enroll_dialog(join_code)

        else:
            home_screen()

    else:

        match st.session_state["login_type"]:

            case "teacher":



                teacher_screen()  
            case "student":

                student_screen()        
            case None:

                home_screen()



main()