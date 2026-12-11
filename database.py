import sqlite3
import pandas as pd

DB_NAME = "qsr_tracker.db"


def get_connection():
    """Open a connection to the local SQLite database file."""
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they do not exist and seed verified QSR research on first run."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            website TEXT,
            headquarters TEXT,
            outlets TEXT,
            recent_expansion TEXT,
            announcement_date TEXT,
            source_url TEXT,
            reason_now TEXT,
            decision_maker TEXT,
            designation TEXT,
            person_source_url TEXT,
            verification_status TEXT DEFAULT 'Verified',
            qualified INTEGER DEFAULT 1
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS outreach_drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER NOT NULL,
            company_name TEXT NOT NULL,
            contact_person TEXT,
            channel TEXT NOT NULL,
            subject TEXT,
            message_body TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS followups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            company_name TEXT NOT NULL,
            contact_person TEXT,
            channel TEXT NOT NULL,
            first_touch_date TEXT,
            followup_date TEXT,
            status TEXT DEFAULT 'Pending',
            notes TEXT,
            FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE SET NULL
        )
    """)

    conn.commit()

    # Seed verified Indian QSR research only if the companies table is empty
    cur.execute("SELECT COUNT(*) FROM companies")
    if cur.fetchone()[0] == 0:
        seed_companies = [
            (
                "Burger Singh (Tipping Mr Pink Pvt Ltd)",
                "https://www.burgersinghonline.com",
                "Gurugram, Haryana",
                "200+ across 100+ cities",
                "Plans 10x Bengaluru expansion (8 to 80 outlets) plus 100 more outlets across Karnataka.",
                "2026-07-21",
                "https://hospitality.economictimes.indiatimes.com/news/restaurants/burger-singh-names-bengaluru-its-fastest-growing-market-plans-10x-scale-up-to-80-outlets/132509350",
                "Rapid South India rollout requires tight franchise vs. corporate spend separation, vendor approval workflows, and automated Tally sync.",
                "Ajaypal Rathore",
                "Director Finance (CA)",
                "https://www.burgersinghonline.com/about-us/",
                "Verified",
                1,
            ),
            (
                "Third Wave Coffee",
                "https://www.thirdwavecoffeeroasters.com",
                "Bengaluru, Karnataka",
                "200+ cafes",
                "Raised $43M in Aug 2026 to fuel store expansion after reaching 200 cafes across India.",
                "2026-08-24",
                "https://www.worldcoffeeportal.com/tag/third-wave-coffee/",
                "Fresh growth capital past 200 cafes puts direct CFO pressure on per-cafe spend governance, vendor approvals, and faster month-end close.",
                "Neelesh Bothra",
                "Chief Financial Officer (CFO)",
                "https://theorg.com/org/third-wave-coffee/person/neelesh-bothra",
                "Verified",
                1,
            ),
            (
                "MB Chicken India (Mary Brown's Chicken)",
                "https://marybrowns.com",
                "Gurugram / Punjab",
                "5 (scaling to 10 by Dec 2026; 21 signed for 2027)",
                "Doubling India network from 5 to 10 outlets across Delhi-NCR & Punjab by Dec 2026, with 21 more signed/under fit-out from Jan 2027.",
                "2026-11-03",
                "https://retail.economictimes.indiatimes.com/news/food-entertainment/food-services/mary-browns-chicken-to-double-india-store-network-to-10-outlets-by-december-targets-220-by-2030/135478799",
                "Opening ~2 outlets/month from Jan 2027 triggers heavy simultaneous fit-out capex, local vendor onboarding, and outlet petty cash.",
                "Anmol Mahajan",
                "CEO & Promoter (CFO not publicly listed)",
                "https://retail.economictimes.indiatimes.com/news/food-entertainment/food-services/mary-browns-chicken-to-double-india-store-network-to-10-outlets-by-december-targets-220-by-2030/135478799",
                "Partially Verified",
                1,
            ),
            (
                "Tossin Pizza",
                "https://tossinpizza.com",
                "Gurugram, Haryana",
                "28 outlets",
                "Expanded to 28 outlets with a new 44-seater dine-in restaurant at DLF Atrium Place, Udyog Vihar, Gurugram.",
                "2026-11-26",
                "https://indianretailer.com/news/tossin-pizza-launches-two-asian-inspired-gourmet-pizzas",
                "At 28 outlets expanding into dine-in corporate hubs, store repairs, local purchases, and petty cash outgrow manual spreadsheets.",
                "Rohit Narang",
                "Founder (CFO not publicly listed)",
                "https://indianretailer.com/news/tossin-pizza-launches-two-asian-inspired-gourmet-pizzas",
                "Partially Verified",
                1,
            ),
            (
                "Boba Bhai",
                "https://bobabhai.com",
                "Bengaluru, Karnataka",
                "120 stores",
                "Raised $18M from Left Lane, Titan & BIG Capital (Nov 2026) after Rs 40 Cr in Mar 2026; scaled to 120 stores across India.",
                "2026-11-19",
                "https://entrackr.com/news/boba-bhai-raises-18-mn-from-left-lane-titan-and-big-capital-12821882",
                "Rapidly scaling Tier-1/2 outlets and new food brands while FY26 losses widened 2.2x makes per-outlet spend limits urgent.",
                "Dhruv Kohli",
                "Founder (CFO not publicly listed)",
                "https://entrepreneur.economictimes.indiatimes.com/news/funding/boba-bhai-raises-40-cr-in-fresh-funding/129443804",
                "Partially Verified",
                1,
            ),
            (
                "Nothing Before Coffee (NBC)",
                "https://nothingbeforecoffee.com",
                "Jaipur, Rajasthan",
                "100+ stores across 45+ cities (targeting 170+ by FY27)",
                "FY26 revenue rose 52% YoY to Rs 90 Cr across 45+ cities (12 states); targeting 170+ outlets across Tier-2/3 India by FY27.",
                "2026-08-27",
                "https://www.indiaretailing.com/nothing-before-coffee-marks-9th-anniversary-targets-170-outlets-by-fy27",
                "Managing store petty cash and regional vendors across 45+ Tier-2/3 cities creates heavy month-end Tally reconciliation drag.",
                "Akshay Kedia",
                "Co-Founder (CFO not publicly listed)",
                "https://www.indiaretailing.com/nothing-before-coffee-marks-9th-anniversary-targets-170-outlets-by-fy27",
                "Partially Verified",
                1,
            ),
            (
                "Paradise Biryani (Paradise Food Court Pvt Ltd)",
                "https://www.paradisefoodcourt.in",
                "Hyderabad, Telangana",
                "57 outlets (targeting ~160 stores)",
                "Investing Rs 25 Cr for 20 new Bengaluru outlets as part of a Rs 100 Cr national push to add 100 new stores.",
                "2026-07-02",
                "https://hospitality.economictimes.indiatimes.com/news/restaurants/paradise-biryani-doubles-down-on-bengaluru-with-20-new-outlets-as-part-of-its-national-push/132132984",
                "Simultaneous rollout across high-street, mall, and cloud kitchen formats spikes multi-city vendor onboarding and fit-out approvals.",
                "Abhik Mitra",
                "Managing Director & CEO (CFO not publicly listed)",
                "https://www.hotelierindia.com/fb/paradise-biryani-plans-20-bengaluru-outlets-as-part-of-its-%E2%82%B9100-crore-national-expansion",
                "Partially Verified",
                1,
            ),
            (
                "abCoffee",
                "https://abcoffee.in",
                "Mumbai, Maharashtra",
                "90+ outlets",
                "Raised Rs 61 Cr Pre-Series B led by Kliff Ventures (K Hospitality) to deepen Mumbai, Delhi-NCR & Bengaluru expansion.",
                "2026-05-26",
                "https://entrepreneur.economictimes.indiatimes.com/news/funding/abcoffee-secures-61-crore-pre-series-b-funding-to-expand-coffee-outlets-across-india/131304719",
                "Deploying Rs 61 Cr into high-density metro kiosks means onboarding dozens of local vendors and controlling store opex.",
                "Abhijeet Anand",
                "Founder & CEO (CFO not publicly listed)",
                "https://entrepreneur.economictimes.indiatimes.com/news/funding/abcoffee-secures-61-crore-pre-series-b-funding-to-expand-coffee-outlets-across-india/131304719",
                "Partially Verified",
                1,
            ),
            (
                "Burma Burma (Hunger Pangs Pvt Ltd)",
                "https://burmaburma.in",
                "Mumbai, Maharashtra",
                "22 restaurants across 9 cities",
                "Scaled to 22 restaurants across 9 Indian cities (incl. 3 new Delhi-NCR outlets) operating with no central kitchen.",
                "2026-06-05",
                "https://www.restroworks.com/restrocast/chirag-chhajer/",
                "Running 22 dine-in restaurants with no central kitchen means every outlet purchases locally—ideal fit for outlet-capped RuPay UPI cards.",
                "Chirag Chhajer",
                "Co-Founder (CFO not publicly listed)",
                "https://www.restroworks.com/restrocast/chirag-chhajer/",
                "Partially Verified",
                1,
            ),
            (
                "Hunger Inc. Hospitality (Bombay Sweet Shop / Bombay Canteen)",
                "https://www.hungerinc.co",
                "Mumbai, Maharashtra",
                "5 retail stores + 18 dark kitchens",
                "Raised Rs 215 Cr (Lighthouse & DSG Consumer Partners) to expand Bombay Sweet Shop beyond Mumbai into Delhi.",
                "2025-10-11",
                "https://www.restaurantindia.in/news/restaurant-india-news-hunger-inc-raises-215-crore-to-fund-expansion-beyond-mumbai.n14101",
                "First expansion outside Mumbai into Delhi plus B2B institutional growth requires multi-city vendor approvals and real-time spend visibility.",
                "Sameer Seth",
                "Co-Founder (CFO not publicly listed)",
                "https://www.indianstartuptimes.com/investment/hunger-inc-secures-%E2%82%B9215-crore-to-fuel-national-expansion-of-its-iconic-food-brands/",
                "Partially Verified",
                1,
            ),
            (
                "California Burrito",
                "https://www.californiaburrito.in",
                "Bengaluru, Karnataka",
                "128 outlets across 6 cities",
                "Crossed 100th store (Feb 2025) and reached ~128 stores across 6 Indian cities; targeting 300 stores by 2030.",
                "2025-02-14",
                "https://hospitalitybizindia.com/news-track/california-burrito-celebrates-100th-store-milestone-expands-footprint-in-india/",
                "Tripling from 100 to 300 stores with 2,000+ staff increases store-manager petty cash, local farm vendor payouts, and multi-city accounting load.",
                "Bert Mueller",
                "Co-Founder (CFO not publicly listed)",
                "https://hospitalitybizindia.com/news-track/california-burrito-celebrates-100th-store-milestone-expands-footprint-in-india/",
                "Partially Verified",
                1,
            ),
            (
                "Blue Tokai Coffee Roasters (Muhavra Enterprises Pvt Ltd)",
                "https://bluetokaicoffee.com",
                "Gurugram, Haryana",
                "240-261 outlets (adding 120 in FY27)",
                "Plans to add 120 new stores in FY27 (entering Ahmedabad, Lucknow & Dubai), targeting 800 outlets by FY30; FY26 revenue Rs 518 Cr.",
                "2026-07-08",
                "https://www.business-standard.com/companies/news/blue-tokai-aims-to-triple-store-count-in-4-years-amid-rising-competition-126070800184_1.html",
                "Opening ~10 stores/month while targeting profitability by Mar 2028 demands strict outlet spend caps and automated ERP/Tally sync.",
                "Shivam Shahi",
                "Co-Founder & COO (CFO not publicly listed)",
                "https://ospyrventures.com/articles/blue-tokai-the-business-behind-the-brand",
                "Partially Verified",
                1,
            ),
        ]

        cur.executemany("""
            INSERT INTO companies (
                company_name, website, headquarters, outlets, recent_expansion,
                announcement_date, source_url, reason_now, decision_maker,
                designation, person_source_url, verification_status, qualified
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_companies)
        conn.commit()

    conn.close()


# --- Company CRUD Functions ---

def get_all_companies():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM companies ORDER BY id ASC", conn)
    conn.close()
    return df


def add_company(data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO companies (
            company_name, website, headquarters, outlets, recent_expansion,
            announcement_date, source_url, reason_now, decision_maker,
            designation, person_source_url, verification_status, qualified
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["company_name"], data["website"], data["headquarters"], data["outlets"],
        data["recent_expansion"], data["announcement_date"], data["source_url"],
        data["reason_now"], data["decision_maker"], data["designation"],
        data["person_source_url"], data["verification_status"], int(data["qualified"])
    ))
    conn.commit()
    conn.close()


def update_company(company_id: int, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE companies SET
            company_name = ?, website = ?, headquarters = ?, outlets = ?,
            recent_expansion = ?, announcement_date = ?, source_url = ?,
            reason_now = ?, decision_maker = ?, designation = ?,
            person_source_url = ?, verification_status = ?, qualified = ?
        WHERE id = ?
    """, (
        data["company_name"], data["website"], data["headquarters"], data["outlets"],
        data["recent_expansion"], data["announcement_date"], data["source_url"],
        data["reason_now"], data["decision_maker"], data["designation"],
        data["person_source_url"], data["verification_status"], int(data["qualified"]),
        company_id
    ))
    conn.commit()
    conn.close()


def delete_company(company_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM companies WHERE id = ?", (company_id,))
    conn.commit()
    conn.close()


# --- Outreach Draft Functions ---

def get_all_drafts():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM outreach_drafts ORDER BY updated_at DESC", conn)
    conn.close()
    return df


def save_draft(company_id: int, company_name: str, contact_person: str, channel: str, subject: str, message_body: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO outreach_drafts (company_id, company_name, contact_person, channel, subject, message_body)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (company_id, company_name, contact_person, channel, subject, message_body))
    conn.commit()
    conn.close()


def delete_draft(draft_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM outreach_drafts WHERE id = ?", (draft_id,))
    conn.commit()
    conn.close()


# --- Follow-up Tracker Functions ---

def get_all_followups():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM followups ORDER BY followup_date ASC", conn)
    conn.close()
    return df


def add_followup(company_id, company_name, contact_person, channel, first_touch_date, followup_date, status, notes):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO followups (company_id, company_name, contact_person, channel, first_touch_date, followup_date, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (company_id, company_name, contact_person, channel, first_touch_date, followup_date, status, notes))
    conn.commit()
    conn.close()


def update_followup_status(followup_id: int, status: str, notes: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE followups SET status = ?, notes = ? WHERE id = ?", (status, notes, followup_id))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    df = get_all_companies()
    print(f"Database ready! Total companies loaded: {len(df)}")