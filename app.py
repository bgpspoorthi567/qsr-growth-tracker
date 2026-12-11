import datetime
import streamlit as st
import pandas as pd
import database as db

# --- Page Configuration ---
st.set_page_config(
    page_title="QSR Growth Intelligence Tracker | Volopay",
    page_icon="🍽️",
    layout="wide",
)

# --- Simple Private Preview Gate ---
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    st.title("QSR Growth Intelligence Tracker")
    code = st.text_input("Enter reviewer passcode to view this private prototype:", type="password")
    if st.button("Unlock"):
        if code == "volopay2026":
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect passcode.")
    st.stop()

# Initialize local SQLite database and seed verified data if empty
db.init_db()

# --- Custom Subtle Styling ---
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .stMetric { background-color: #f8fafc; border: 1px solid #e2e8f0; padding: 12px 16px; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.title("QSR Growth Intelligence Tracker")
st.caption("Volopay Growth Engine • Indian Multi-Location QSR & Restaurant Chains (5–100+ Outlets)")

# --- Load Fresh Data ---
companies_df = db.get_all_companies()
drafts_df = db.get_all_drafts()
followups_df = db.get_all_followups()

# --- Navigation Tabs ---
tab_dash, tab_companies, tab_dm, tab_outreach, tab_followups, tab_export = st.tabs([
    "Dashboard",
    "Company Research",
    "Decision-Makers",
    "Outreach Generator",
    "Follow-up Tracker",
    "Export CSV",
])

# =========================================================
# TAB 1: DASHBOARD
# =========================================================
with tab_dash:
    st.subheader("Pipeline Overview")

    total_companies = len(companies_df)
    verified_triggers = int((companies_df["source_url"].fillna("").str.startswith("http")).sum()) if total_companies else 0
    decision_makers = int((companies_df["decision_maker"].fillna("").str.strip() != "").sum()) if total_companies else 0
    qualified_prospects = int(companies_df["qualified"].sum()) if total_companies else 0
    outreach_drafts = len(drafts_df)
    followups_pending = int((followups_df["status"] == "Pending").sum()) if len(followups_df) else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Companies Researched", total_companies)
    c2.metric("Verified Triggers", verified_triggers)
    c3.metric("Decision-Makers", decision_makers)
    c4.metric("Qualified Prospects", qualified_prospects)
    c5.metric("Outreach Drafts", outreach_drafts)
    c6.metric("Follow-ups Pending", followups_pending)

    st.divider()

    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.markdown("#### Latest Verified Expansion Triggers")
        if not companies_df.empty:
            preview = companies_df[[
                "company_name", "headquarters", "outlets", "announcement_date",
                "decision_maker", "verification_status", "source_url"
            ]].copy()
            st.dataframe(
                preview,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "company_name": "Company",
                    "headquarters": "HQ",
                    "outlets": "Outlets",
                    "announcement_date": "Trigger Date",
                    "decision_maker": "Decision-Maker",
                    "verification_status": "Status",
                    "source_url": st.column_config.LinkColumn("Source Link", display_text="Open Source"),
                },
            )
        else:
            st.info("No companies found yet. Add one in the Company Research tab.")

    with col_right:
        st.markdown("#### Verification Breakdown")
        if not companies_df.empty:
            status_counts = companies_df["verification_status"].value_counts()
            st.bar_chart(status_counts)
            st.info(
                "**Research Integrity Note:** 'Verified' means both the expansion trigger and a dedicated Finance Leader/CFO are publicly verified. "
                "'Partially Verified' means the trigger and Founder/CEO/COO are verified while a dedicated CFO is not publicly listed."
            )

# =========================================================
# TAB 2: COMPANY RESEARCH (SEARCH, VIEW, ADD, EDIT, DELETE)
# =========================================================
with tab_companies:
    st.subheader("Company Research Database")

    # Search & Filter Controls
    f1, f2, f3 = st.columns([2, 1, 1])
    search_query = f1.text_input("Search by company, city, trigger, or decision-maker", placeholder="e.g., Bengaluru, Burger Singh, funding...")
    status_filter = f2.selectbox("Verification Status", ["All", "Verified", "Partially Verified", "Unverified"])
    qualified_only = f3.checkbox("Qualified Prospects Only", value=False)

    filtered_df = companies_df.copy()
    if search_query.strip():
        q = search_query.strip().lower()
        mask = (
            filtered_df["company_name"].fillna("").str.lower().str.contains(q)
            | filtered_df["headquarters"].fillna("").str.lower().str.contains(q)
            | filtered_df["recent_expansion"].fillna("").str.lower().str.contains(q)
            | filtered_df["decision_maker"].fillna("").str.lower().str.contains(q)
        )
        filtered_df = filtered_df[mask]
    if status_filter != "All":
        filtered_df = filtered_df[filtered_df["verification_status"] == status_filter]
    if qualified_only:
        filtered_df = filtered_df[filtered_df["qualified"] == 1]

    st.caption(f"Showing {len(filtered_df)} of {len(companies_df)} researched companies")

    st.dataframe(
        filtered_df[[
            "id", "company_name", "headquarters", "outlets", "recent_expansion",
            "announcement_date", "source_url", "reason_now", "verification_status"
        ]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "id": "ID",
            "company_name": "Company",
            "headquarters": "HQ",
            "outlets": "Outlets",
            "recent_expansion": "Recent Expansion Activity",
            "announcement_date": "Date",
            "source_url": st.column_config.LinkColumn("Source URL", display_text="View Article"),
            "reason_now": "Why Approach Now",
            "verification_status": "Verification",
        },
    )

    st.divider()
    action_add, action_edit, action_delete = st.tabs(["+ Add New Company", "Edit Company", "Delete Company"])

    # --- ADD COMPANY ---
    with action_add:
        with st.form("add_company_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            name = col1.text_input("Company Name *")
            website = col2.text_input("Website", placeholder="https://...")
            hq = col1.text_input("Headquarters", placeholder="e.g., Bengaluru, Karnataka")
            outlets = col2.text_input("Number of Outlets (if verifiable)", placeholder="e.g., 25 outlets")
            expansion = st.text_area("Recent Expansion Activity *", placeholder="Describe the verified store launch, city entry, or funding...")
            c_date, c_src = st.columns([1, 2])
            ann_date = c_date.date_input("Announcement Date", value=datetime.date.today())
            src_url = c_src.text_input("Original Source URL *", placeholder="https://...")
            reason_now = st.text_area("Why Volopay Should Approach Now *")

            dm_col1, dm_col2 = st.columns(2)
            dm_name = dm_col1.text_input("Finance Decision-Maker Name")
            dm_role = dm_col2.text_input("Designation", placeholder="e.g., CFO / Head of Finance / Founder")
            dm_src = st.text_input("Decision-Maker Source URL (LinkedIn / News / Official Site)")

            v_col1, v_col2 = st.columns(2)
            v_status = v_col1.selectbox("Verification Status", ["Verified", "Partially Verified", "Unverified"])
            qual = v_col2.checkbox("Mark as Qualified Prospect", value=True)

            submitted = st.form_submit_button("Save Company Record", type="primary")
            if submitted:
                if not name.strip() or not expansion.strip():
                    st.error("Please fill in at least Company Name and Recent Expansion Activity.")
                else:
                    db.add_company({
                        "company_name": name.strip(),
                        "website": website.strip(),
                        "headquarters": hq.strip(),
                        "outlets": outlets.strip() or "Unavailable",
                        "recent_expansion": expansion.strip(),
                        "announcement_date": str(ann_date),
                        "source_url": src_url.strip(),
                        "reason_now": reason_now.strip(),
                        "decision_maker": dm_name.strip() or "Unavailable",
                        "designation": dm_role.strip() or "Unavailable",
                        "person_source_url": dm_src.strip(),
                        "verification_status": v_status,
                        "qualified": qual,
                    })
                    st.success(f"Added '{name.strip()}' to the database!")
                    st.rerun()

    # --- EDIT COMPANY ---
    with action_edit:
        if companies_df.empty:
            st.info("No companies available to edit.")
        else:
            options = {f"{row['id']} — {row['company_name']}": row for _, row in companies_df.iterrows()}
            selected_label = st.selectbox("Select a company to edit", list(options.keys()))
            row = options[selected_label]

            with st.form("edit_company_form"):
                col1, col2 = st.columns(2)
                e_name = col1.text_input("Company Name", value=row["company_name"] or "")
                e_web = col2.text_input("Website", value=row["website"] or "")
                e_hq = col1.text_input("Headquarters", value=row["headquarters"] or "")
                e_outlets = col2.text_input("Number of Outlets", value=row["outlets"] or "")
                e_exp = st.text_area("Recent Expansion Activity", value=row["recent_expansion"] or "")
                c_date, c_src = st.columns([1, 2])
                e_date = c_date.text_input("Announcement Date (YYYY-MM-DD)", value=row["announcement_date"] or "")
                e_src = c_src.text_input("Source URL", value=row["source_url"] or "")
                e_reason = st.text_area("Why Approach Now", value=row["reason_now"] or "")

                dm1, dm2 = st.columns(2)
                e_dm = dm1.text_input("Decision-Maker", value=row["decision_maker"] or "")
                e_role = dm2.text_input("Designation", value=row["designation"] or "")
                e_dm_src = st.text_input("Decision-Maker Source URL", value=row["person_source_url"] or "")

                statuses = ["Verified", "Partially Verified", "Unverified"]
                curr_idx = statuses.index(row["verification_status"]) if row["verification_status"] in statuses else 0
                v1, v2 = st.columns(2)
                e_status = v1.selectbox("Verification Status", statuses, index=curr_idx)
                e_qual = v2.checkbox("Qualified Prospect", value=bool(row["qualified"]))

                if st.form_submit_button("Update Company Record", type="primary"):
                    db.update_company(int(row["id"]), {
                        "company_name": e_name.strip(),
                        "website": e_web.strip(),
                        "headquarters": e_hq.strip(),
                        "outlets": e_outlets.strip(),
                        "recent_expansion": e_exp.strip(),
                        "announcement_date": e_date.strip(),
                        "source_url": e_src.strip(),
                        "reason_now": e_reason.strip(),
                        "decision_maker": e_dm.strip(),
                        "designation": e_role.strip(),
                        "person_source_url": e_dm_src.strip(),
                        "verification_status": e_status,
                        "qualified": e_qual,
                    })
                    st.success(f"Updated '{e_name.strip()}'!")
                    st.rerun()

    # --- DELETE COMPANY (WITH CONFIRMATION) ---
    with action_delete:
        if companies_df.empty:
            st.info("No companies available to delete.")
        else:
            del_options = {f"{row['id']} — {row['company_name']}": int(row["id"]) for _, row in companies_df.iterrows()}
            del_label = st.selectbox("Select company to delete", list(del_options.keys()), key="del_select")
            confirm_del = st.checkbox(f"I confirm I want to permanently delete **{del_label}** and its saved drafts.")
            if st.button("Delete Permanently", type="primary", disabled=not confirm_del):
                db.delete_company(del_options[del_label])
                st.warning(f"Deleted '{del_label}'.")
                st.rerun()

# =========================================================
# TAB 3: DECISION-MAKER RESEARCH
# =========================================================
with tab_dm:
    st.subheader("Verified Finance Decision-Makers")
    if companies_df.empty:
        st.info("No decision-makers found.")
    else:
        dm_df = companies_df[[
            "decision_maker", "designation", "company_name", "headquarters",
            "person_source_url", "verification_status"
        ]].copy()
        st.dataframe(
            dm_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "decision_maker": "Person Name",
                "designation": "Designation",
                "company_name": "Company",
                "headquarters": "HQ",
                "person_source_url": st.column_config.LinkColumn("Profile / Credible Source", display_text="Verify Source"),
                "verification_status": "Verification Status",
            },
        )

# =========================================================
# TAB 4: OUTREACH GENERATOR
# =========================================================
with tab_outreach:
    st.subheader("Personalized First-Touch Outreach Generator")

    if companies_df.empty:
        st.info("Add a company first to generate outreach.")
    else:
        comp_map = {f"{row['company_name']} ({row['decision_maker']})": row for _, row in companies_df.iterrows()}
        selected_comp_label = st.selectbox("Choose Researched Company", list(comp_map.keys()))
        comp = comp_map[selected_comp_label]

        channel = st.radio("Communication Channel", ["Email", "LinkedIn"], horizontal=True)

        first_name = (comp["decision_maker"] or "there").split()[0]
        comp_short = comp["company_name"].split("(")[0].strip()

        if st.button("Generate Personalized Draft"):
            if channel == "Email":
                default_subject = f"{comp_short}'s expansion & outlet-level spend control"
                default_body = (
                    f"Hi {first_name},\n\n"
                    f"Saw the recent update on {comp_short}: {comp['recent_expansion']}\n\n"
                    f"When Indian QSR chains expand outlets at this pace, two things usually get messy fast—store-level petty cash/local vendor payouts and month-end reconciliation back into Tally.\n\n"
                    f"At Volopay, we help multi-location finance teams replace untracked petty cash with outlet-capped UPI-enabled RuPay corporate cards, set simple vendor approval workflows, and sync expenses directly into Tally/Zoho.\n\n"
                    f"Open to a quick 10-minute chat next week to see if this fits how your team is scaling spend controls?\n\n"
                    f"Best,\n[Your Name]\nVolopay"
                )
            else:
                default_subject = "LinkedIn Note"
                default_body = (
                    f"Hi {first_name} — congrats on {comp_short}'s recent expansion ({comp['recent_expansion']}). "
                    f"As outlets scale, managing store-level petty cash and vendor approvals across locations usually adds heavy month-end Tally work. "
                    f"We help multi-outlet teams control store spend with capped RuPay UPI corporate cards + Tally sync. Would love to share a 1-page Multi-Outlet Finance Readiness Checklist if useful?"
                )
            st.session_state["draft_subject"] = default_subject
            st.session_state["draft_body"] = default_body

        subject_val = st.text_input("Subject Line (for Email)", value=st.session_state.get("draft_subject", f"{comp_short}'s outlet expansion & spend control"))
        body_val = st.text_area("Editable Outreach Message", value=st.session_state.get("draft_body", ""), height=220)

        if st.button("Save Outreach Draft", type="primary"):
            if not body_val.strip():
                st.error("Please generate or write a message before saving.")
            else:
                db.save_draft(
                    int(comp["id"]),
                    comp["company_name"],
                    comp["decision_maker"],
                    channel,
                    subject_val.strip(),
                    body_val.strip(),
                )
                st.success("Outreach draft saved to local database!")
                st.rerun()

    st.divider()
    st.markdown("#### Saved Outreach Drafts")
    if drafts_df.empty:
        st.info("No saved drafts yet. Generate and save a message above.")
    else:
        for _, d in drafts_df.iterrows():
            with st.expander(f"[{d['channel']}] {d['company_name']} — {d['contact_person']} ({d['subject']})"):
                st.text(d["message_body"])
                if st.button("Delete Draft", key=f"del_draft_{d['id']}"):
                    db.delete_draft(int(d["id"]))
                    st.rerun()

# =========================================================
# TAB 5: FOLLOW-UP TRACKER
# =========================================================
with tab_followups:
    st.subheader("Outreach & Follow-up Tracker")

    with st.expander("+ Log New Outreach / Follow-up", expanded=True):
        with st.form("add_followup_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            comp_names = companies_df["company_name"].tolist() if not companies_df.empty else ["Other"]
            f_company = c1.selectbox("Company", comp_names)
            matched_row = companies_df[companies_df["company_name"] == f_company].iloc[0] if not companies_df.empty else None
            default_contact = matched_row["decision_maker"] if matched_row is not None else ""
            f_contact = c2.text_input("Contact Person", value=default_contact)

            c3, c4, c5 = st.columns(3)
            f_channel = c3.selectbox("Channel", ["Email", "LinkedIn", "Warm Intro (CA/VC)", "Phone / WhatsApp"])
            today = datetime.date.today()
            f_first_date = c4.date_input("First-Touch Date", value=today)
            f_next_date = c5.date_input("Follow-up Date (+5 days)", value=today + datetime.timedelta(days=5))

            f_status = st.selectbox("Outreach Status", ["Pending", "Sent", "Replied", "Meeting Booked", "Not Interested"])
            f_notes = st.text_area("Notes / Objections", placeholder="e.g., Mentioned they use bank cards + Tally; send objection reply.")

            if st.form_submit_button("Save Follow-up", type="primary"):
                comp_id = int(matched_row["id"]) if matched_row is not None else None
                db.add_followup(
                    comp_id, f_company, f_contact.strip(), f_channel,
                    str(f_first_date), str(f_next_date), f_status, f_notes.strip()
                )
                st.success(f"Follow-up logged for {f_company}!")
                st.rerun()

    st.markdown("#### Active Follow-up Pipeline")
    if followups_df.empty:
        st.info("No follow-ups logged yet.")
    else:
        st.dataframe(
            followups_df[["id", "company_name", "contact_person", "channel", "first_touch_date", "followup_date", "status", "notes"]],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("##### Quick Status Update")
        fu_map = {f"#{r['id']} — {r['company_name']} ({r['contact_person']})": r for _, r in followups_df.iterrows()}
        sel_fu = st.selectbox("Select Follow-up to Update", list(fu_map.keys()))
        fu_row = fu_map[sel_fu]
        statuses = ["Pending", "Sent", "Replied", "Meeting Booked", "Not Interested"]
        idx = statuses.index(fu_row["status"]) if fu_row["status"] in statuses else 0
        new_status = st.selectbox("New Status", statuses, index=idx, key="upd_status")
        new_notes = st.text_input("Update Notes", value=fu_row["notes"] or "", key="upd_notes")
        if st.button("Update Follow-up"):
            db.update_followup_status(int(fu_row["id"]), new_status, new_notes.strip())
            st.success("Follow-up updated!")
            st.rerun()

# =========================================================
# TAB 6: EXPORT CSV
# =========================================================
with tab_export:
    st.subheader("Export Research & Pipeline Data")
    st.write("Download your verified company research, outreach drafts, or follow-up tracker as clean CSV files.")

    e1, e2, e3 = st.columns(3)
    e1.download_button(
        label="Download Companies CSV",
        data=companies_df.to_csv(index=False).encode("utf-8"),
        file_name="volopay_qsr_companies.csv",
        mime="text/csv",
        type="primary",
    )
    e2.download_button(
        label="Download Outreach Drafts CSV",
        data=drafts_df.to_csv(index=False).encode("utf-8"),
        file_name="volopay_qsr_outreach_drafts.csv",
        mime="text/csv",
    )
    e3.download_button(
        label="Download Follow-ups CSV",
        data=followups_df.to_csv(index=False).encode("utf-8"),
        file_name="volopay_qsr_followups.csv",
        mime="text/csv",
    )