import streamlit as st
import pandas as pd
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="ProfitPilot AI", layout="wide")

st.title("🚀 ProfitPilot AI")
st.caption("AI Decision Engine for E-commerce Profit Growth")
st.info("🚀 AI-powered decision engine that helps e-commerce managers find profit leaks, reduce ad waste, and improve profitability instantly.")
st.success("🏆 Hackathon Ready AI System")

page = st.sidebar.radio(
    "Navigation",
    [
    "Upload Reports",
    "KPI Dashboard",
    "Profit Leak Detector",
    "AI Action Plan",
    "AI Chat Assistant",
    "What-if Simulator",
    "CEO Report"
]
)

if "sales" not in st.session_state:
    st.session_state.sales = None
if "ads" not in st.session_state:
    st.session_state.ads = None
if "returns" not in st.session_state:
    st.session_state.returns = None

if page == "Upload Reports":
    st.header("Upload Reports")

    sales_file = st.file_uploader("Upload Sales Report CSV", type=["csv"])
    ads_file = st.file_uploader("Upload Ads Report CSV", type=["csv"])
    returns_file = st.file_uploader("Upload Returns Report CSV", type=["csv"])

    if sales_file:
        st.session_state.sales = pd.read_csv(sales_file)
        st.success("Sales report uploaded successfully")

    if ads_file:
        st.session_state.ads = pd.read_csv(ads_file)
        st.success("Ads report uploaded successfully")

    if returns_file:
        st.session_state.returns = pd.read_csv(returns_file)
        st.success("Returns report uploaded successfully")

    if st.session_state.sales is not None:
        st.subheader("Sales Preview")
        st.dataframe(st.session_state.sales)

    if st.session_state.ads is not None:
        st.subheader("Ads Preview")
        st.dataframe(st.session_state.ads)

    if st.session_state.returns is not None:
        st.subheader("Returns Preview")
        st.dataframe(st.session_state.returns)

if page == "KPI Dashboard":
    st.header("KPI Dashboard")

    sales = st.session_state.sales
    ads = st.session_state.ads
    returns = st.session_state.returns

    if sales is None or ads is None or returns is None:
        st.warning("Please upload all 3 reports first.")
    else:
        total_revenue = sales["revenue"].sum()
        total_orders = sales["orders"].sum()
        total_spend = ads["spend"].sum()
        total_ad_sales = ads["ad_sales"].sum()
        total_returns = returns["return_qty"].sum()

        roas = total_ad_sales / total_spend if total_spend else 0
        acos = (total_spend / total_ad_sales) * 100 if total_ad_sales else 0
        return_rate = (total_returns / total_orders) * 100 if total_orders else 0

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
        c2.metric("Total Orders", f"{total_orders}")
        c3.metric("Ad Spend", f"₹{total_spend:,.0f}")
        c4.metric("ROAS", f"{roas:.2f}X")
        c5.metric("Return Rate", f"{return_rate:.2f}%")

        st.metric("ACOS", f"{acos:.2f}%")
        st.subheader("Revenue by SKU")
        st.bar_chart(sales.groupby("sku")["revenue"].sum())

        st.subheader("Ad Spend by SKU")
        st.bar_chart(ads.groupby("sku")["spend"].sum())

if page == "Profit Leak Detector":
    st.header("Profit Leak Detector")

    sales = st.session_state.sales
    ads = st.session_state.ads
    returns = st.session_state.returns

    if sales is None or ads is None or returns is None:
        st.warning("Please upload all 3 reports first.")
    else:
        sales_summary = sales.groupby("sku").agg({
            "product_name": "first",
            "orders": "sum",
            "revenue": "sum",
            "cost_price": "sum"
        }).reset_index()

        ads_summary = ads.groupby("sku").agg({
            "spend": "sum",
            "ad_sales": "sum"
        }).reset_index()

        returns_summary = returns.groupby("sku").agg({
            "return_qty": "sum",
            "return_reason": "first"
        }).reset_index()

        df = sales_summary.merge(ads_summary, on="sku", how="left")
        df = df.merge(returns_summary, on="sku", how="left")

        df["spend"] = df["spend"].fillna(0)
        df["ad_sales"] = df["ad_sales"].fillna(0)
        df["return_qty"] = df["return_qty"].fillna(0)
        df["return_reason"] = df["return_reason"].fillna("No return issue")

        df["acos"] = (df["spend"] / df["ad_sales"].replace(0, 1)) * 100
        df["return_rate"] = (df["return_qty"] / df["orders"].replace(0, 1)) * 100
        df["gross_profit"] = df["revenue"] - df["cost_price"] - df["spend"]

        def problem(row):
            if row["gross_profit"] < 0:
                return "Loss Making SKU"
            if row["acos"] > 40:
                return "High ACOS"
            if row["return_rate"] > 15:
                return "High Return Rate"
            return "Healthy"

        def action(row):
            if row["gross_profit"] < 0:
                return "Pause ads and review pricing/cost"
            if row["acos"] > 40:
                return "Reduce bid or pause weak campaign"
            if row["return_rate"] > 15:
                return "Fix image, title, packaging, or expectation issue"
            return "Scale slowly"

        df["problem"] = df.apply(problem, axis=1)
        df["suggested_action"] = df.apply(action, axis=1)

        st.dataframe(df)
if page == "AI Action Plan":
    st.header("🤖 AI Action Plan (Real AI)")

    sales = st.session_state.sales
    ads = st.session_state.ads
    returns = st.session_state.returns

    if sales is None or ads is None or returns is None:
        st.warning("Please upload all 3 reports first.")
    else:
        if st.button("Generate AI Insights"):

            data_summary = f"""
            SALES DATA:
            {sales.to_string(index=False)}

            ADS DATA:
            {ads.to_string(index=False)}

            RETURNS DATA:
            {returns.to_string(index=False)}
            """

            prompt = f"""
            You are an expert e-commerce business consultant.

            Analyze the data and give:
            1. Top profit leaks
            2. Root causes
            3. Actionable steps
            4. Priority (High/Medium/Low)
            5. Growth opportunities

            Keep answers practical and easy to understand.

            DATA:
            {data_summary}
            """

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert business analyst."},
                    {"role": "user", "content": prompt}
                ]
            )

            report_text = response.choices[0].message.content

            st.subheader("📊 AI Insights")
            st.markdown(report_text)

            st.download_button(
                label="📥 Download AI Report",
                data=report_text,
                file_name="profitpilot_ai_report.txt",
                mime="text/plain"
            )

if page == "AI Chat Assistant":
    st.header("💬 Ask AI About Your Business")

    sales = st.session_state.sales
    ads = st.session_state.ads
    returns = st.session_state.returns

    if sales is None or ads is None or returns is None:
        st.warning("Please upload all reports first.")
    else:
        st.markdown("### 💡 Try asking:")
        st.markdown("""
        - Which SKU should I scale?
        - Where am I losing money?
        - Which campaign should I stop?
        - How can I improve ROAS?
        """)

        user_question = st.text_input("Ask any business question")

        if st.button("Ask AI"):
            if user_question.strip() == "":
                st.warning("Please type a question first.")
            else:
                data_summary = f"""
                SALES:
                {sales.to_string(index=False)}

                ADS:
                {ads.to_string(index=False)}

                RETURNS:
                {returns.to_string(index=False)}
                """

                prompt = f"""
                You are a senior e-commerce growth consultant.

                Answer in this format ONLY:

                ### Final Answer
                Give direct answer in 2-3 lines.

                ### Why
                Explain the reason using uploaded data.

                ### What to do next
                Give 3-5 clear action points.

                Keep it short, practical, and business-focused.

                QUESTION:
                {user_question}

                DATA:
                {data_summary}
                """

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert e-commerce business analyst."},
                        {"role": "user", "content": prompt}
                    ]
                )

                st.subheader("AI Answer")
                st.markdown(response.choices[0].message.content)

if page == "What-if Simulator":
    st.header("What-if Simulator")

    sales = st.session_state.sales
    ads = st.session_state.ads
    returns = st.session_state.returns

    if sales is None or ads is None or returns is None:
        st.warning("Please upload all 3 reports first.")
    else:
        ad_reduction = st.slider("Reduce Ad Spend by %", 0, 50, 20)
        return_reduction = st.slider("Reduce Returns by %", 0, 50, 10)

        total_spend = ads["spend"].sum()
        total_returns = returns["return_qty"].sum()
        avg_order_value = sales["revenue"].sum() / sales["orders"].sum()

        ad_saving = total_spend * ad_reduction / 100
        return_saving = total_returns * avg_order_value * return_reduction / 100
        total_saving = ad_saving + return_saving

        st.metric("Estimated Ad Saving", f"₹{ad_saving:,.0f}")
        st.metric("Estimated Return Saving", f"₹{return_saving:,.0f}")
        st.metric("Total Profit Improvement", f"₹{total_saving:,.0f}")

if page == "CEO Report":
    st.header("CEO Report")

    sales = st.session_state.sales
    ads = st.session_state.ads
    returns = st.session_state.returns

    if sales is None or ads is None or returns is None:
        st.warning("Please upload all 3 reports first.")
    else:
        total_revenue = sales["revenue"].sum()
        total_orders = sales["orders"].sum()
        total_spend = ads["spend"].sum()
        total_ad_sales = ads["ad_sales"].sum()
        total_returns = returns["return_qty"].sum()

        roas = total_ad_sales / total_spend if total_spend else 0
        acos = (total_spend / total_ad_sales) * 100 if total_ad_sales else 0
        return_rate = (total_returns / total_orders) * 100 if total_orders else 0

        report = f"""
        Executive Summary:

        Total revenue is ₹{total_revenue:,.0f} from {total_orders} orders.
        Total ad spend is ₹{total_spend:,.0f}.
        ROAS is {roas:.2f}X and ACOS is {acos:.2f}%.
        Return rate is {return_rate:.2f}%.

        Key Business Action:
        1. Reduce spend on high ACOS SKUs.
        2. Fix high-return products by improving images, title, size clarity, and packaging.
        3. Scale profitable SKUs with low return rate.
        4. Review loss-making SKUs immediately.
        """

        st.write(report)