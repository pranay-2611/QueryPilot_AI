
import streamlit as st
import plotly.express as px

from database import get_schema, execute_query
from ai_engine import generate_sql, explain_sql

# Page configuration
st.set_page_config(
    page_title="QueryPilot AI",
    page_icon="🚀",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

h1 {
    color: #2563eb;
}

.stButton>button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    width: 100%;
}

</style>
""", unsafe_allow_html=True)

# Header
st.title("🚀 QueryPilot AI")

st.subheader(
    "Your AI-Powered Natural Language to SQL Assistant"
)

st.write(
    "Ask questions about your company database "
    "in simple English."
)

# Sidebar
st.sidebar.title("⚙️ QueryPilot Dashboard")

st.sidebar.info(
    "AI-powered database analytics assistant"
)

page = st.sidebar.radio(
    "Navigation",
    ["AI Query Assistant", "Database Overview"]
)

# Database Overview
if page == "Database Overview":

    st.header("📊 Database Overview")

    try:
        schema = get_schema()

        st.code(schema, language="text")

        st.success("Database connected successfully!")

    except Exception as e:
        st.error(str(e))

# AI Query Assistant
else:

    st.header("💬 Ask Your Database")

    question = st.text_area(
        "Enter your question:",
        placeholder="Example: Show all employees from IT department",
        height=100
    )

    if st.button("Generate SQL & Run Query"):

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            try:

                with st.spinner("Generating SQL using AI..."):

                    schema = get_schema()

                    sql_query = generate_sql(
                        question,
                        schema
                    )

                st.subheader("📝 Generated SQL")

                st.code(sql_query, language="sql")

                with st.spinner("Executing SQL query..."):

                    df = execute_query(sql_query)

                st.subheader("📋 Query Results")

                if df.empty:

                    st.info("No records found.")

                else:

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                    st.success(
                        f"{len(df)} records returned."
                    )

                    st.subheader("📈 Data Visualization")

                    numeric_columns = df.select_dtypes(
                        include="number"
                    ).columns.tolist()

                    if len(numeric_columns) > 0:

                        x_column = st.selectbox(
                            "Select X-axis",
                            df.columns.tolist()
                        )

                        y_column = st.selectbox(
                            "Select Y-axis",
                            numeric_columns
                        )

                        chart_type = st.selectbox(
                            "Select chart type",
                            ["Bar Chart", "Line Chart", "Scatter Plot"]
                        )

                        if chart_type == "Bar Chart":

                            fig = px.bar(
                                df,
                                x=x_column,
                                y=y_column,
                                title="QueryPilot AI Analytics"
                            )

                        elif chart_type == "Line Chart":

                            fig = px.line(
                                df,
                                x=x_column,
                                y=y_column,
                                title="QueryPilot AI Analytics"
                            )

                        else:

                            fig = px.scatter(
                                df,
                                x=x_column,
                                y=y_column,
                                title="QueryPilot AI Analytics"
                            )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    else:

                        st.info(
                            "No numeric columns available for chart generation."
                        )

                # SQL Explanation
                st.subheader("🧠 AI SQL Explanation")

                with st.spinner("Explaining SQL..."):

                    explanation = explain_sql(sql_query)

                st.write(explanation)

            except Exception as e:

                st.error(f"Error: {e}")

# Footer
st.divider()

st.caption(
    "QueryPilot AI | Intelligent Database Analytics Assistant"
)