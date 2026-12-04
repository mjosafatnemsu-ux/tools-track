
# ===== PART 1: IMPORTS AND PAGE SETUP =====
import streamlit as st          # builds the web page
import pandas as pd             # makes tables
from datetime import date       # gets today's date

st.set_page_config(page_title="Tools Track", layout="wide")

# ===== PART 2: STORAGE =====
# session_state remembers data while the app is open.
# This runs only the first time, to create sample tools.
if "tools" not in st.session_state:
    st.session_state.tools = [
        {"ID": "T001", "Name": "Hammer", "Status": "Available", "Borrower": "", "Date": ""},
        {"ID": "T002", "Name": "Electric Drill", "Status": "Borrowed", "Borrower": "Juan Cruz", "Date": str(date.today())},
        {"ID": "T003", "Name": "Multimeter", "Status": "Damaged", "Borrower": "", "Date": ""},
    ]


# ===== PART 3: FUNCTIONS =====
def find_tool(tool_id):
    """Return the tool with this ID, or None if there is none."""
    for tool in st.session_state.tools:
        if tool["ID"] == tool_id:
            return tool
    return None


def count_status(status):
    """Count how many tools have this status."""
    count = 0
    for tool in st.session_state.tools:
        if tool["Status"] == status:
            count = count + 1
    return count


def add_tool(tool_id, name):
    """Check the inputs, then add a new tool."""
    tool_id = tool_id.strip().upper()   # remove extra spaces, use capitals
    name = name.strip()

    if tool_id == "" or name == "":
        st.error("Please enter both Tool ID and Tool Name.")
    elif find_tool(tool_id) is not None:
        st.warning("That Tool ID already exists.")
    else:
        st.session_state.tools.append(
            {"ID": tool_id, "Name": name, "Status": "Available", "Borrower": "", "Date": ""}
        )
        st.success(name + " was added.")


def update_tool(tool_id, action, borrower):
    """Borrow, return, or mark a tool as damaged."""
    tool = find_tool(tool_id)
    borrower = borrower.strip()

    if action == "Borrow":
        if tool["Status"] != "Available":
            st.warning("Only Available tools can be borrowed.")
        elif borrower == "":
            st.error("Please enter the borrower's name.")
        else:
            tool["Status"] = "Borrowed"
            tool["Borrower"] = borrower
            tool["Date"] = str(date.today())
            st.success(tool["Name"] + " borrowed by " + borrower + ".")
    elif action == "Return":
        if tool["Status"] == "Available":
            st.warning("This tool is already available.")
        else:
            tool["Status"] = "Available"    # also used after a repair
            tool["Borrower"] = ""
            tool["Date"] = ""
            st.success(tool["Name"] + " is now available.")
    else:  # Mark as Damaged
        tool["Status"] = "Damaged"
        tool["Borrower"] = ""
        tool["Date"] = ""
        st.success(tool["Name"] + " marked as damaged.")


# ===== PART 4: PAGE TITLE AND TABS =====
st.title("🔧 Tools Track")
st.write("A Web-Based Workshop Tools Inventory & Monitoring System")

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Manage Tools", "Records", "About Team"])

# ===== PART 5: MANAGE TOOLS =====
# This is written before the Dashboard so the counts update right away.
with tab2:
    st.header("Add a New Tool")
    with st.form("add_form", clear_on_submit=True):
        new_id = st.text_input("Tool ID (example: T004)")
        new_name = st.text_input("Tool Name")
        if st.form_submit_button("Add Tool"):
            add_tool(new_id, new_name)

    st.header("Borrow / Return / Damaged")
    with st.form("update_form"):
        ids = [tool["ID"] for tool in st.session_state.tools]
        chosen_id = st.selectbox("Select Tool ID (see names in Records)", ids)
        action = st.radio("Action", ["Borrow", "Return", "Mark as Damaged"])
        borrower = st.text_input("Borrower Name (for Borrow only)")
        if st.form_submit_button("Submit"):
            update_tool(chosen_id, action, borrower)

# ===== PART 6: DASHBOARD =====
with tab1:
    st.header("Dashboard")
    available = count_status("Available")
    borrowed = count_status("Borrowed")
    damaged = count_status("Damaged")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Tools", len(st.session_state.tools))
    col2.metric("Available", available)
    col3.metric("Borrowed", borrowed)
    col4.metric("Damaged", damaged)

    chart_data = pd.DataFrame(
        {"Status": ["Available", "Borrowed", "Damaged"],
         "Count": [available, borrowed, damaged]}
    )
    st.bar_chart(chart_data, x="Status", y="Count")

# ===== PART 7: RECORDS =====
with tab3:
    st.header("Records")
    table = pd.DataFrame(st.session_state.tools)

    search = st.text_input("Search by tool name")
    status_filter = st.selectbox("Filter by status", ["All", "Available", "Borrowed", "Damaged"])

    if search:
        table = table[table["Name"].str.contains(search, case=False, regex=False)]
    if status_filter != "All":
        table = table[table["Status"] == status_filter]

    st.dataframe(table, hide_index=True)

    st.download_button(
        "Download CSV",
        data=table.to_csv(index=False),
        file_name="tools_records.csv",
        mime="text/csv",
    )

# ===== PART 8: ABOUT TEAM =====
with tab4:
    st.header("About Team")
    st.write("Rogemae A. Reyes: UI/UX & Layout Lead")
    st.write("Myrna P. Josafat: Logic & Core Programmer")
    st.write("Rhanch Mher Layno: Data, Deployment & QA Lead")