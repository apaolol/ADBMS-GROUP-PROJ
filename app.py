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
    "matched": "#146c67",
    "unverified": "#716b65",
    "monthly": "#526b80",
    "ink": "#263746",
    "rule": "#dce4eb",
    "label": "#ffffff",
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
statement = st.container(key="award_statement")
with statement:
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

with st.container(key="award_filters"):
    filter_column, scope_column = st.columns([4, 5], vertical_alignment="center")
    with filter_column:
        scope = SCOPES[st.radio("Award scope", list(SCOPES), horizontal=True)]
    with scope_column:
        st.header("Award value by scope")
        scope_rows = []
        for kind in dict.fromkeys(row[2] for row in groups):
            matched = sum(row[5] for row in groups if row[2] == kind and row[0] == "Matched")
            unverified = sum(row[5] for row in groups if row[2] == kind and row[0] == "Unverified")
            scope_rows.append(
                f'<tr><th scope="row">{SCOPE_LABELS.get(kind, "Needs review")}</th>'
                f"<td>₱{matched:,.2f}</td><td>₱{unverified:,.2f}</td></tr>"
            )
        st.html(f"""
            <table class="scope-table" aria-label="Award value across all scopes">
                <thead><tr><th scope="col">Scope</th><th scope="col">Matched</th>
                    <th scope="col">Unverified</th></tr></thead>
                <tbody>{''.join(scope_rows)}</tbody>
            </table>
        """)
        st.caption("Both scopes are shown here. Mixed contract values may include items other than food.")
selected = [row for row in groups if scope is None or row[2] == scope]
counts = {status: sum(row[4] for row in selected if row[0] == status) for status in STATUSES}
amounts = {status: sum(row[5] for row in selected if row[0] == status) for status in STATUSES}
total_count, total_amount = sum(counts.values()), sum(amounts.values())

if not total_count:
    st.info("No award records match this scope.")
    st.stop()

unverified_share = amounts["Unverified"] / total_amount if total_amount else 0
matched_share = counts["Matched"] / total_count
statement.html(f"""
    <dl class="award-totals">
        <div><dt>{'All candidates' if scope is None else 'Selected awards'}</dt><dd>₱{total_amount:,.2f}</dd>
            <dd>{total_count:,} award records</dd></div>
        <div class="matched"><dt>Office matched</dt><dd>₱{amounts['Matched']:,.2f}</dd>
            <dd>{counts['Matched']:,} records ({matched_share:.1%} by count)</dd></div>
        <div class="unverified"><dt>Office unverified</dt><dd>₱{amounts['Unverified']:,.2f}</dd>
            <dd>{counts['Unverified']:,} records ({unverified_share:.1%} by value)</dd></div>
    </dl>
""")
st.caption("Office matches come from city procurement documents.")

monthly_panel, coverage_panel = st.columns([2, 1])
with monthly_panel, st.container(key="monthly_sheet", border=True):
    st.header("Award value by month")
    monthly = [
        {
            "month": month_abbr[month],
            "month_start": f"2025-{month:02d}-01T00:00:00Z",
            "amount": float(sum(row[5] for row in selected if row[3].month == month)),
            "count": sum(row[4] for row in selected if row[3].month == month),
        }
        for month in range(1, 13)
    ]
    trend = alt.Chart(alt.Data(values=monthly)).mark_bar(color=CHART_COLORS["monthly"]).encode(
        x=alt.X("utcyearmonth(month_start):T", title=None, scale=alt.Scale(type="utc"),
                axis=alt.Axis(
                    format="%b", labelAngle=0, labelOverlap="greedy", grid=False,
                    values=[alt.DateTime(year=2025, month=month, date=15, utc=True)
                            for month in range(1, 13)],
                )),
        y=alt.Y("amount:Q", title="Contract value (₱)", axis=alt.Axis(format="~s", tickCount=5)),
        tooltip=[alt.Tooltip("month:N", title="Month"), alt.Tooltip("count:Q", title="Awards"),
                 alt.Tooltip("amount:Q", title="Value (₱)", format=",.2f")],
    ).properties(description="Monthly total of published contract awards in the selected scope.")
    show_chart(trend, 238)
    st.caption("Months use the export date, which can differ from the signed award date.")

with coverage_panel, st.container(key="coverage_sheet", border=True):
    st.header("Office verification")
    st.html("""
        <ul class="chart-key" aria-label="Office verification legend">
            <li class="matched">Matched</li><li class="unverified">Unverified</li>
        </ul>
    """)
    coverage = []
    for measure, share in [
        ("By count", matched_share),
        ("By value", float(amounts["Matched"] / total_amount) if total_amount else 0),
    ]:
        end = 0 if measure == "By value" and not total_amount else 1
        coverage.extend([
            {"measure": measure, "status": "Matched", "start": 0, "end": share, "share": share},
            {"measure": measure, "status": "Unverified", "start": share,
             "end": end, "share": end - share},
        ])
    base = alt.Chart(alt.Data(values=coverage)).encode(
        y=alt.Y("measure:N", title=None, sort=["By count", "By value"]),
        tooltip=[alt.Tooltip("measure:N", title="Measure"), alt.Tooltip("status:N", title="Office status"),
                 alt.Tooltip("share:Q", title="Share", format=".1%")],
    )
    percentage_axis = alt.Axis(format=".0%", values=[0, 0.5, 1], grid=False)
    bars = base.mark_bar(size=26).encode(
        x=alt.X("start:Q", title=None, scale=alt.Scale(domain=[0, 1]), axis=percentage_axis),
        x2="end:Q",
        color=alt.Color(
            "status:N", legend=None,
            scale=alt.Scale(domain=STATUSES, range=[CHART_COLORS["matched"], CHART_COLORS["unverified"]]),
        ),
    )
    labels = base.transform_filter(alt.datum.share >= 0.13).transform_calculate(
        midpoint="(datum.start + datum.end) / 2",
    ).mark_text(color=CHART_COLORS["label"], fontSize=11, fontWeight=600).encode(
        x=alt.X("midpoint:Q", title=None, axis=percentage_axis),
        text=alt.Text("share:Q", format=".1%"),
    )
    split = (bars + labels).properties(
        description=f"{matched_share:.1%} of records have a matched office. "
                    f"{unverified_share:.1%} of award value has an unverified office.",
    )
    show_chart(split, 144)
    st.markdown(f"**{unverified_share:.1%} of award value** has an unverified requesting office.")

with st.container(key="office_sheet", border=True):
    st.header("Matched awards by office")
    office_data = [
        {"office": office, "count": sum(row[4] for row in selected if row[1] == office),
         "amount": sum(row[5] for row in selected if row[1] == office)}
        for office in {row[1] for row in selected if row[0] == "Matched"}
    ]
    office_data.sort(key=lambda row: (-row["amount"], row["office"]))
    if office_data:
        top = [
            {**row, "amount": float(row["amount"]), "label": row["office"].title().replace("'S", "'s")}
            for row in office_data[:8]
        ]
        rank = alt.Chart(alt.Data(values=top)).mark_bar(color=CHART_COLORS["matched"], size=15).encode(
            x=alt.X("amount:Q", title="Contract value (₱)", axis=alt.Axis(format="~s")),
            y=alt.Y("label:N", title=None, sort=[row["label"] for row in top],
                    axis=alt.Axis(labelLimit=178, labelOverlap=False)),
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

st.header("Award records")
status = st.selectbox("Office status", ["All statuses", *STATUSES], key="office_status")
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
