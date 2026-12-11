# Volopay India — QSR Growth Intelligence Tracker

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://qsr-growth-tracker-vinni0806.streamlit.app/)(pass:volopay2026)

**Live Application:** [https://qsr-growth-tracker-vinni0806.streamlit.app/](https://qsr-growth-tracker-vinni0806.streamlit.app/)

A B2B growth intelligence and pipeline tracking application built with **Python, Streamlit, SQLite, and Pandas**. Designed for **Volopay India**, this tool centralizes verified expansion triggers across Indian Quick Service Restaurant (QSR) and multi-location hospitality chains (5–150 outlets) to streamline finance-focused outbound prospecting.

---

## Business Context

When multi-outlet QSR brands raise institutional capital, sign master franchise agreements, or expand into new cities, store-level operational spending scales faster than manual accounting controls. Ad-hoc store petty cash, fragmented local vendor payouts, and physical receipt chasing create month-end reconciliation bottlenecks before ledger entries reach Tally.

This tracker turns public expansion milestones into actionable outbound intelligence by mapping verified growth triggers directly to finance decision-makers (CFOs, Finance Heads, and Founders).

---

## Core Features

* **Verified Expansion Pipeline:** Tracks company HQ, current outlet footprint, exact expansion milestone, trigger date, source URLs, finance decision-maker, and tailored Volopay value proposition.
* **Dynamic Pipeline Filtering:** Filter target accounts in real time by **HQ City**, **Outlet Count Range** (5–150+ slider), and **Outreach Status** (`New`, `Drafted`, `Contacted`, `Replied`, `Qualified`).
* **Real-Time KPI Summary:** Displays total matching QSR accounts, average outlet footprint, and leads ready for first-touch outreach.
* **Inline Lead Capture & Status Management:** Add newly verified QSR triggers and update outreach stages directly from the dashboard using parameterized SQLite queries.
* **1-Click CSV Export:** Export filtered prospect lists for CRM import or outbound email sequencing.

---

## Repository Structure

```text
├── app.py                   # Streamlit UI, sidebar filters, KPI cards, forms, and CSV export
├── database.py              # SQLite database initialization and parameterized CRUD operations
├── qsr_growth_tracker.db    # SQLite database containing verified Indian QSR expansion leads
├── requirements.txt         # Python package dependencies
└── README.md                # Project documentation
