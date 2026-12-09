import streamlit as st
import pandas as pd
import sqlite3
import mysql.connector


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Athlete Management System",
    page_icon="🏆",
    layout="wide"
)


# DATABASE CONNECTIONmysql -u root -p
def get_connection(db_type):

    if db_type == "SQLite":
        conn = sqlite3.connect("sqlite_athlete_db.db")
        return conn, "?", "athletes"

    else:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="mysql_athlete_db"
        )
        return conn, "%s", "mysql_athletes"


# READ ALL RECORDS
def read_records(db_type):

    conn = None
    try:
        conn, placeholder, table = get_connection(db_type)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM " + table)
        records = cursor.fetchall()

        return records

    except Exception as e:
        st.error(f"Database Error: {e}")
        return []

    finally:
        if conn:
            conn.close()


# CREATE RECORD
def insert_record(db_type, athlete):

    conn = None
    try:
        conn, placeholder, table = get_connection(db_type)
        cursor = conn.cursor()

        query = (
            "INSERT INTO " + table +
            " VALUES (" + ", ".join([placeholder] * 5) + ")"
        )

        cursor.execute(query, athlete)
        conn.commit()

        return True

    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Error: {e}")
        return False

    finally:
        if conn:
            conn.close()


# UPDATE RECORD
def update_record(db_type, athlete):

    conn = None
    try:
        conn, placeholder, table = get_connection(db_type)
        cursor = conn.cursor()

        query = (
            "UPDATE " + table +
            " SET Name = " + placeholder +
            ", Age = " + placeholder +
            ", Sport = " + placeholder +
            ", Performance = " + placeholder +
            " WHERE Athlete_ID = " + placeholder
        )

        cursor.execute(
            query,
            (athlete[1], athlete[2], athlete[3],
             athlete[4], athlete[0])
        )

        conn.commit()
        return cursor.rowcount > 0

    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Error: {e}")
        return False

    finally:
        if conn:
            conn.close()


# DELETE RECORD
def delete_record(db_type, athlete_id):

    conn = None
    try:
        conn, placeholder, table = get_connection(db_type)
        cursor = conn.cursor()

        query = (
            "DELETE FROM " + table +
            " WHERE Athlete_ID = " + placeholder
        )

        cursor.execute(query, (athlete_id,))
        conn.commit()

        return cursor.rowcount > 0

    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Error: {e}")
        return False

    finally:
        if conn:
            conn.close()


# APPLICATION TITLE
st.title("🏆 Athlete Management System")
st.caption("Manage athlete records using SQLite and MySQL")

st.divider()


# SIDEBAR NAVIGATION
st.sidebar.title("Navigation")

db_type = st.sidebar.selectbox(
    "Select Database",
    ["SQLite", "MySQL"]
)

page = st.sidebar.radio(
    "Select Operation",
    ["Create", "Read", "Update", "Delete"]
)

st.sidebar.divider()

st.sidebar.info(
    f"Selected Database: {db_type}"
)


# DATABASE STATUS
try:
    test_conn, _, _ = get_connection(db_type)
    test_conn.close()
    st.success(f"{db_type} Database Connected Successfully")

except Exception as e:
    st.error(f"Database Connection Failed: {e}")
    st.stop()


# CREATE PAGE
if page == "Create":

    st.header("➕ Add New Athlete")
    st.write("Enter the athlete details below.")

    with st.form("create_form"):

        athlete_id = st.number_input(
            "Athlete ID",
            min_value=1,
            step=1
        )

        name = st.text_input("Athlete Name")

        age = st.number_input(
            "Age",
            min_value=1,
            max_value=100,
            step=1
        )

        sport = st.selectbox(
            "Sport",
            ["Badminton", "Football", "Cricket", "Basketball", "Tennis", "Other"]
        )

        performance = st.number_input(
            "Performance Score",
            min_value=0,
            max_value=100,
            step=1
        )

        submitted = st.form_submit_button(
            "Insert Record",
            use_container_width=True
        )

        if submitted:

            if not name.strip():
                st.warning("Please enter the athlete name.")

            else:
                athlete = (
                    athlete_id,
                    name.strip(),
                    age,
                    sport,
                    performance
                )

                if insert_record(db_type, athlete):
                    st.success("Athlete Record Inserted Successfully!")


# READ PAGE
elif page == "Read":

    st.header("📋 Athlete Records")

    records = read_records(db_type)

    columns = [
        "Athlete ID",
        "Name",
        "Age",
        "Sport",
        "Performance"
    ]

    if records:

        df = pd.DataFrame(records, columns=columns)

        st.subheader("All Athlete Records")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.divider()

        st.subheader("Search Athlete")

        search_type = st.radio(
            "Search By",
            ["Athlete ID", "Sport"],
            horizontal=True
        )

        if search_type == "Athlete ID":

            search_id = st.number_input(
                "Enter Athlete ID",
                min_value=1,
                step=1
            )

            if st.button("Search", use_container_width=True):

                result = df[df["Athlete ID"] == search_id]

                if not result.empty:
                    st.success("Athlete Record Found")
                    st.dataframe(
                        result,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.warning("No Athlete Found")

        else:

            search_sport = st.selectbox(
                "Select Sport",
                sorted(df["Sport"].dropna().unique())
            )

            if st.button("Search", use_container_width=True):

                result = df[df["Sport"] == search_sport]

                if not result.empty:
                    st.success("Matching Records Found")
                    st.dataframe(
                        result,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.warning("No Records Found")

    else:
        st.info("No Athlete Records Available.")


# UPDATE PAGE
elif page == "Update":

    st.header("✏️ Update Athlete Details")

    records = read_records(db_type)

    if records:

        athlete_ids = [row[0] for row in records]

        selected_id = st.selectbox(
            "Select Athlete ID",
            athlete_ids
        )

        selected = next(
            row for row in records if row[0] == selected_id
        )

        st.subheader("Edit Athlete Information")

        with st.form("update_form"):

            name = st.text_input(
                "Athlete Name",
                value=selected[1]
            )

            age = st.number_input(
                "Age",
                min_value=1,
                max_value=100,
                value=int(selected[2])
            )

            sport = st.selectbox(
                "Sport",
                ["Badminton", "Football", "Cricket",
                 "Basketball", "Tennis", "Other"],
                index=(
                    ["Badminton", "Football", "Cricket",
                     "Basketball", "Tennis", "Other"].index(selected[3])
                    if selected[3] in
                    ["Badminton", "Football", "Cricket",
                     "Basketball", "Tennis", "Other"]
                    else 5
                )
            )

            performance = st.number_input(
                "Performance Score",
                min_value=0,
                max_value=100,
                value=int(selected[4])
            )

            submitted = st.form_submit_button(
                "Update Record",
                use_container_width=True
            )

            if submitted:

                if not name.strip():
                    st.warning("Please enter the athlete name.")

                else:
                    athlete = (
                        selected_id,
                        name.strip(),
                        age,
                        sport,
                        performance
                    )

                    if update_record(db_type, athlete):
                        st.success("Athlete Record Updated Successfully!")

                    else:
                        st.warning("No changes made or record not found.")

    else:
        st.info("No Athlete Records Available to Update.")


# DELETE PAGE
elif page == "Delete":

    st.header("🗑️ Delete Athlete Record")

    records = read_records(db_type)

    if records:

        athlete_ids = [row[0] for row in records]

        selected_id = st.selectbox(
            "Select Athlete ID to Delete",
            athlete_ids
        )

        selected = next(
            row for row in records if row[0] == selected_id
        )

        st.subheader("Selected Athlete")

        st.write(f"**Name:** {selected[1]}")
        st.write(f"**Age:** {selected[2]}")
        st.write(f"**Sport:** {selected[3]}")
        st.write(f"**Performance:** {selected[4]}")

        st.warning(
            "Are you sure you want to delete this athlete record?"
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this record."
        )

        if st.button(
            "Delete Record",
            disabled=not confirm,
            use_container_width=True
        ):

            if delete_record(db_type, selected_id):
                st.success("Athlete Record Deleted Successfully!")

            else:
                st.error("Unable to delete the record.")

    else:
        st.info("No Athlete Records Available to Delete.")
