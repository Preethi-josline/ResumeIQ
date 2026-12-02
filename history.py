
import html
import json
import sqlite3
from datetime import datetime

import streamlit as st

DB_PATH = "resume_history.db"


def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
        """)


def save_analysis(job_title, result):
    created_at = datetime.now().strftime("%d %b %Y, %I:%M %p")

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            INSERT INTO analyses (job_title, created_at, result_json)
            VALUES (?, ?, ?)
            """,
            (
                job_title.strip() or "Not specified",
                created_at,
                json.dumps(result)
            )
        )
        return cursor.lastrowid


def get_analysis_history():
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT id, job_title, created_at, result_json
            FROM analyses
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


def get_analysis_by_id(analysis_id):
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute("""
            SELECT id, job_title, created_at, result_json
            FROM analyses
            WHERE id = ?
        """, (analysis_id,)).fetchone()

    return dict(row) if row else None


def delete_analysis(analysis_id):
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            "DELETE FROM analyses WHERE id = ?",
            (analysis_id,)
        )


initialize_database()


def render_history_page(create_pdf_report):

    st.markdown("""
    <div class="hero">
        <h1>Analysis History</h1>
        <p>Review previous resume analyses, compare results and download reports.</p>
    </div>
    """, unsafe_allow_html=True)

    history = get_analysis_history()

    if not history:
        st.info(
            "No saved analyses yet. Analyze a resume first, and your results "
            "will appear here automatically."
        )

    else:
        # Generate fresh display numbers every time history is loaded.
        # Database IDs remain unchanged for internal operations.
        serial_numbers = {
            item["id"]: index
            for index, item in enumerate(history, start=1)
        }

        st.markdown(
            '<div class="section-heading">Saved Analyses</div>',
            unsafe_allow_html=True
        )

        history_rows = []

        for item in history:
            saved_result = json.loads(item["result_json"])

            history_rows.append({
                "No.": serial_numbers[item["id"]],
                "Date": item["created_at"],
                "Target Role": item["job_title"],
                "ATS Score": f"{saved_result.get('score', 0)}/100",
                "Job Skill Match": f"{saved_result.get('skill_match', 0)}%",
                "Keyword Coverage": f"{saved_result.get('keyword_coverage', 0)}%"
            })

        st.dataframe(
            history_rows,
            use_container_width=True,
            hide_index=True
        )

        # Compare two analyses
        st.markdown(
            '<div class="section-heading">Compare Two Analyses</div>',
            unsafe_allow_html=True
        )

        if len(history) >= 2:

            labels = {
                item["id"]: (
                    f"#{serial_numbers[item['id']]} · "
                    f"{item['job_title']} · "
                    f"{item['created_at']} · ATS "
                    f"{json.loads(item['result_json']).get('score', 0)}"
                )
                for item in history
            }

            compare_col1, compare_col2 = st.columns(2)

            with compare_col1:
                first_id = st.selectbox(
                    "First analysis",
                    options=list(labels.keys()),
                    format_func=lambda value: labels[value],
                    key="history_compare_first"
                )

            with compare_col2:
                second_options = [
                    item_id
                    for item_id in labels
                    if item_id != first_id
                ]

                second_id = st.selectbox(
                    "Second analysis",
                    options=second_options,
                    format_func=lambda value: labels[value],
                    key="history_compare_second"
                )

            first_item = get_analysis_by_id(first_id)
            second_item = get_analysis_by_id(second_id)

            if first_item and second_item:

                first_result = json.loads(first_item["result_json"])
                second_result = json.loads(second_item["result_json"])

                st.caption(
                    "Compare the two selected analyses. Results may involve "
                    "different target job descriptions."
                )

                first_metrics, second_metrics = st.columns(2, gap="large")

                with first_metrics:
                    st.markdown(
                        "**" + html.escape(first_item["job_title"]) + "**"
                    )
                    st.metric(
                        "ATS Score",
                        f"{first_result.get('score', 0)}/100"
                    )
                    st.metric(
                        "Job Skill Match",
                        f"{first_result.get('skill_match', 0)}%"
                    )
                    st.metric(
                        "Keyword Coverage",
                        f"{first_result.get('keyword_coverage', 0)}%"
                    )

                with second_metrics:
                    st.markdown(
                        "**" + html.escape(second_item["job_title"]) + "**"
                    )
                    st.metric(
                        "ATS Score",
                        f"{second_result.get('score', 0)}/100",
                        delta=(
                            f"{second_result.get('score', 0) - first_result.get('score', 0):+} points"
                        )
                    )
                    st.metric(
                        "Job Skill Match",
                        f"{second_result.get('skill_match', 0)}%",
                        delta=(
                            f"{second_result.get('skill_match', 0) - first_result.get('skill_match', 0):+}%"
                        )
                    )
                    st.metric(
                        "Keyword Coverage",
                        f"{second_result.get('keyword_coverage', 0)}%",
                        delta=(
                            f"{second_result.get('keyword_coverage', 0) - first_result.get('keyword_coverage', 0):+}%"
                        )
                    )

                st.markdown("**Matched skills comparison**")

                first_skills = set(first_result.get("matched", []))
                second_skills = set(second_result.get("matched", []))

                common_skills = sorted(first_skills & second_skills)
                newly_matched = sorted(second_skills - first_skills)
                no_longer_matched = sorted(first_skills - second_skills)

                skill_a, skill_b = st.columns(2)

                with skill_a:
                    st.caption("Common matched skills")
                    st.write(
                        ", ".join(common_skills) if common_skills else "None"
                    )

                with skill_b:
                    st.caption("Newly matched in the second analysis")
                    st.write(
                        ", ".join(newly_matched) if newly_matched else "None"
                    )

                if no_longer_matched:
                    st.caption(
                        "Matched in the first analysis only: "
                        + ", ".join(no_longer_matched)
                    )

        else:
            st.info("Complete at least two analyses to compare results.")

        # View or delete a saved analysis
        st.markdown(
            '<div class="section-heading">View or Delete a Saved Analysis</div>',
            unsafe_allow_html=True
        )

        record_labels = {
            item["id"]: (
                f"#{serial_numbers[item['id']]} · "
                f"{item['job_title']} · "
                f"{item['created_at']}"
            )
            for item in history
        }

        selected_id = st.selectbox(
            "Choose a saved analysis",
            options=list(record_labels.keys()),
            format_func=lambda value: record_labels[value],
            key="history_action_record"
        )

        selected_record = get_analysis_by_id(selected_id)

        if selected_record:

            selected_result = json.loads(
                selected_record["result_json"]
            )

            st.write(
                f"**{selected_record['job_title']}** · "
                f"ATS Score: **{selected_result.get('score', 0)}/100**"
            )

            report_bytes = create_pdf_report(
                selected_result,
                selected_record["job_title"]
            )

            st.download_button(
                "Download This Analysis Report",
                data=report_bytes,
                file_name=f"ResumeIQ_Report_{selected_id}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key=f"download_history_{selected_id}"
            )

            st.warning(
                "Deleting a saved analysis is permanent. It will not affect "
                "your original resume file."
            )

            if st.button(
                "Delete Selected Analysis",
                type="secondary",
                key=f"delete_history_{selected_id}"
            ):
                delete_analysis(selected_id)
                st.success("Saved analysis deleted.")
                st.rerun()

    st.markdown(
        '<div class="footer">ResumeIQ · Your analysis history is stored locally</div>',
        unsafe_allow_html=True
    )
