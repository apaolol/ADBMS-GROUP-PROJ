from calendar import month_abbr
from pathlib import Path

import altair as alt
import duckdb
import streamlit as st


FOLDER = Path(__file__).resolve().parent
GOLD = FOLDER / "gold.parquet"
SILVER = FOLDER / "silver.parquet"
SCOPES = {
    "All candidates": None,
    "Food titles": "food_title",
    "Mixed or needs review": "mixed_or_needs_line_review",
}
SCOPE_LABELS = {
    "food_title": "Food titles",
    "mixed_or_needs_line_review": "Mixed or review",
    "needs_review": "Needs review",
}
STATUSES = ["Matched", "Unverified"]
CHART_COLORS = {
    "matched": "#aa493b",
    "unverified": "#786b63",
    "ink": "#3f342f",
    "rule": "#e8dfd9",
}


@st.cache_data(show_spinner=False)
def load_data(gold_modified, silver_modified):
    with duckdb.connect() as connection:
        groups = connection.execute("""
            SELECT office_status, requesting_office, scope, award_month,
                   award_count, award_amount_php
            FROM read_parquet(?)
        """, [str(GOLD)]).fetchall()
        records = connection.execute("""
            SELECT award_date AS "Export date", award_title AS "Award",
                   requesting_office AS "Requesting office", office_status AS "Office status",
                   amount_php AS "Award amount", purchase_request AS "Purchase request",
                   supplier AS "Supplier", award_url AS "Award source",
                   office_document_url AS "Office evidence", scope
            FROM read_parquet(?)
            ORDER BY award_date DESC, award_id
        """, [str(SILVER)]).df()
    return groups, records


def status_color():
    return alt.Color(
        "office_status:N", title="Office status",
        scale=alt.Scale(domain=STATUSES, range=[CHART_COLORS["matched"], CHART_COLORS["unverified"]]),
        legend=None,
    )


def show_chart(chart, height):
    chart = (
        chart.properties(
            width="container", height=height,
            autosize=alt.AutoSizeParams(type="fit", contains="padding", resize=True),
        )
        .configure(background="transparent", font="system-ui")
        .configure_view(stroke=None)
        .configure_axis(
            domain=False, ticks=False, labelColor=CHART_COLORS["ink"],
            titleColor=CHART_COLORS["ink"], gridColor=CHART_COLORS["rule"],
            labelFontSize=12, labelPadding=7, titlePadding=12,
        )
    )
    st.altair_chart(chart, width="stretch", theme=None)


st.set_page_config(page_title="Naa Na Sad Tay Pa-Catering?", layout="wide")
st.html(FOLDER / "tokens.css")
st.html(FOLDER / "dashboard.css")
st.title("Naa Na Sad Tay Pa-Catering?")
st.markdown("2025 catering, meal and snack awards for the City of Cagayan de Oro")

if not GOLD.is_file() or not SILVER.is_file():
    st.error("Run extract.py, transform.py, and gold.py to load the dashboard.")
    st.stop()

try:
    groups, records = load_data(GOLD.stat().st_mtime_ns, SILVER.stat().st_mtime_ns)
except (duckdb.Error, OSError):
    st.error("The award data could not be read. Run transform.py and gold.py to regenerate it.")
    st.stop()

scope = SCOPES[st.radio("Award scope", list(SCOPES), horizontal=True)]
selected = [row for row in groups if scope is None or row[2] == scope]
counts = {status: sum(row[4] for row in selected if row[0] == status) for status in STATUSES}
amounts = {status: sum(row[5] for row in selected if row[0] == status) for status in STATUSES}
total_count, total_amount = sum(counts.values()), sum(amounts.values())

if not total_count:
    st.info("No award records match this scope.")
    st.stop()

unverified_share = amounts["Unverified"] / total_amount if total_amount else 0
matched_share = counts["Matched"] / total_count
st.html(f"""
    <dl class="award-totals">
        <div><dt>All candidates</dt><dd>₱{total_amount:,.2f}</dd>
            <dd>{total_count:,} award records</dd></div>
        <div><dt>Office matched</dt><dd>₱{amounts['Matched']:,.2f}</dd>
            <dd>{counts['Matched']:,} records ({matched_share:.1%} by count)</dd></div>
        <div><dt>Office unverified</dt><dd>₱{amounts['Unverified']:,.2f}</dd>
            <dd>{counts['Unverified']:,} records ({unverified_share:.1%} by value)</dd></div>
    </dl>
""")
st.caption("Contract amounts include mixed packages. Office matches come from city procurement documents.")
st.html("""
    <ul class="chart-key" aria-label="Chart legend">
        <li class="matched">Office matched</li><li class="unverified">Office unverified</li>
    </ul>
""")

monthly_panel, coverage_panel = st.columns([2, 1])
with monthly_panel, st.container(key="monthly_sheet", border=True):
    st.subheader("Award value by month")
    monthly = [
        {
            "office_status": status,
            "month": month_abbr[month],
            "amount": float(sum(row[5] for row in selected if row[0] == status and row[3].month == month)),
            "count": sum(row[4] for row in selected if row[0] == status and row[3].month == month),
        }
        for month in range(1, 13)
        for status in STATUSES
    ]
    trend = alt.Chart(alt.Data(values=monthly)).mark_bar().encode(
        x=alt.X("month:O", title=None, sort=list(month_abbr)[1:],
                axis=alt.Axis(labelAngle=0, labelOverlap="greedy")),
        y=alt.Y("amount:Q", stack="zero", title="Contract value (₱)", axis=alt.Axis(format="~s")),
        color=status_color(),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("office_status:N", title="Office status"),
                 alt.Tooltip("count:Q", title="Awards"), alt.Tooltip("amount:Q", title="Value (₱)", format=",.2f")],
    ).properties(description="Monthly published award values, stacked by requesting-office verification.")
    show_chart(trend, 222)
    st.caption("Months use the export date, which can differ from the signed award date.")

with coverage_panel, st.container(key="coverage_sheet", border=True):
    st.subheader("Office verification")
    coverage = [
        {"measure": measure, "office_status": status, "share": share}
        for status in STATUSES
        for measure, share in [
            ("By count", counts[status] / total_count),
            ("By value", float(amounts[status] / total_amount) if total_amount else 0),
        ]
    ]
    split = alt.Chart(alt.Data(values=coverage)).mark_bar(size=24).encode(
        x=alt.X("share:Q", title=None, scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format=".0%", tickCount=3)),
        y=alt.Y("measure:N", title=None, sort=["By count", "By value"]),
        color=status_color(),
        tooltip=[alt.Tooltip("measure:N", title="Measure"), alt.Tooltip("office_status:N", title="Office status"),
                 alt.Tooltip("share:Q", title="Share", format=".1%")],
    ).properties(description=f"{matched_share:.1%} of records have a matched office. "
                             f"{unverified_share:.1%} of award value has an unverified office.")
    show_chart(split, 148)
    st.markdown(f"**{unverified_share:.1%} of award value** has an unverified requesting office.")

office_panel, scope_panel = st.columns([2, 1])
with office_panel, st.container(key="office_sheet", border=True):
    st.subheader("Matched awards by office")
    office_data = [
        {"office": office, "count": sum(row[4] for row in selected if row[1] == office),
         "amount": sum(row[5] for row in selected if row[1] == office)}
        for office in {row[1] for row in selected if row[0] == "Matched"}
    ]
    office_data.sort(key=lambda row: (-row["amount"], row["office"]))
    if office_data:
        top = [{**row, "amount": float(row["amount"])} for row in office_data[:8]]
        rank = alt.Chart(alt.Data(values=top)).mark_bar(color=CHART_COLORS["matched"], size=15).encode(
            x=alt.X("amount:Q", title="Contract value (₱)", axis=alt.Axis(format="~s")),
            y=alt.Y("office:N", title=None, sort=[row["office"] for row in top],
                    axis=alt.Axis(labelLimit=182, labelOverlap=False)),
            tooltip=[alt.Tooltip("office:N", title="Office"), alt.Tooltip("count:Q", title="Awards"),
                     alt.Tooltip("amount:Q", title="Value (₱)", format=",.2f")],
        ).properties(description="The eight matched requesting offices with the highest published award value.")
        show_chart(rank, max(122, len(top) * 26))
        with st.expander(f"View all {len(office_data)} matched offices"):
            st.dataframe(
                [{"Requesting office": row["office"], "Awards": row["count"],
                  "Award amount": float(row["amount"])} for row in office_data],
                hide_index=True,
                column_config={"Award amount": st.column_config.NumberColumn(format="₱ %.2f")},
            )
    else:
        st.info("No candidate in this scope has a documented requesting office.")

with scope_panel, st.container(key="scope_sheet", border=True):
    st.subheader("Award value by scope")
    scope_data = [
        {"scope": SCOPE_LABELS.get(kind, "Needs review"), "office_status": status,
         "amount": float(sum(row[5] for row in groups if row[2] == kind and row[0] == status))}
        for kind in dict.fromkeys(row[2] for row in groups)
        for status in STATUSES
    ]
    mix = alt.Chart(alt.Data(values=scope_data)).mark_bar(size=23).encode(
        x=alt.X("amount:Q", title="Contract value (₱)", axis=alt.Axis(format="~s", tickCount=4)),
        y=alt.Y("scope:N", title=None, sort=list(SCOPE_LABELS.values())),
        color=status_color(),
        tooltip=[alt.Tooltip("scope:N", title="Scope"), alt.Tooltip("office_status:N", title="Office status"),
                 alt.Tooltip("amount:Q", title="Value (₱)", format=",.2f")],
    ).properties(description="Published award values grouped by title scope and office status.")
    show_chart(mix, 148)
    st.caption("Both scopes are shown here. Mixed contract values may include items other than food.")

st.header("Award records")
status = st.selectbox("Office status", ["All statuses", *STATUSES])
visible = records if scope is None else records.loc[records["scope"] == scope]
if status != "All statuses":
    visible = visible.loc[visible["Office status"] == status]
st.caption(f"{len(visible):,} records. Open the source or office evidence from the table.")
if visible.empty:
    st.info("No award records match these filters.")
else:
    st.dataframe(
        visible.drop(columns="scope"),
        hide_index=True,
        height=345,
        column_order=["Award", "Award amount", "Office status", "Requesting office",
                      "Award source", "Office evidence", "Export date", "Purchase request", "Supplier"],
        column_config={
            "Award": st.column_config.TextColumn(width="large"),
            "Award amount": st.column_config.NumberColumn(format="₱ %.2f"),
            "Award source": st.column_config.LinkColumn(display_text="Open award"),
            "Office evidence": st.column_config.LinkColumn(display_text="Open evidence"),
            "Export date": st.column_config.DateColumn(format="MMM D, YYYY"),
        },
    )
st.caption("[PhilGEPS-derived source](https://lovethephilippines.com/agencies/city-of-cagayan-de-oro)")
