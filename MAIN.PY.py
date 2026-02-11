import pandas as pd


def load_data():
    calls = pd.read_csv("call_logs.csv")
    sales = pd.read_csv("sales_data.csv")
    agents = pd.read_csv("agents.csv")
    return calls, sales, agents


def process_data(calls, sales, agents):

    calls["crm_id"] = calls["crm_id"].astype(str).str.strip()
    sales["crm_id"] = sales["crm_id"].astype(str).str.strip()

    calls["call_status"] = calls["call_status"].str.lower()

    # attach agent names
    calls = calls.merge(agents, on="agent_id", how="left")

    # merge sales
    df = calls.merge(sales, on="crm_id", how="left")

    df["sale_flag"] = df["sale_amount"].notna().astype(int)

    return df


def generate_report(df):

    report = (
        df.groupby("agent_name")
        .agg(
            total_calls=("crm_id", "count"),
            connected_calls=("call_status", lambda x: (x == "connected").sum()),
            total_sales=("sale_flag", "sum"),
            total_revenue=("sale_amount", "sum")
        )
        .reset_index()
    )

    report["total_revenue"] = report["total_revenue"].fillna(0)
    report["conversion_rate"] = (
        report["total_sales"] / report["total_calls"]
    ).round(2)

    return report


def main():
    print("Running CRM analytics pipeline...")

    calls, sales, agents = load_data()
    df = process_data(calls, sales, agents)
    report = generate_report(df)

    report.to_csv("final_report.csv", index=False)

    print("Report generated successfully.")


if __name__ == "__main__":
    main()
