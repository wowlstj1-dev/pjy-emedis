from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from src.data import load_csv
from src.forecast import forecast_monthly

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="전국 외식업 데이터 인사이트", page_icon="🍽️", layout="wide")
st.title("🍽️ 전국 외식업 데이터 인사이트")
st.caption("소비·시장·지역 데이터 분석 및 AI 예측 | 데이터 기준일은 각 원천 파일의 갱신일을 따릅니다.")

spending = load_csv(DATA / "consumer_spending.csv")
businesses = load_csv(DATA / "business_status.csv")
industry = load_csv(DATA / "industry_stats.csv")
prices = load_csv(DATA / "food_prices.csv")

with st.sidebar:
    st.header("분석 조건")
    st.caption("각 데이터 파일이 존재하면 해당 데이터만 분석합니다.")
    available = []
    if not spending.empty and "region" in spending:
        available = sorted(spending["region"].dropna().astype(str).unique().tolist())
    selected_regions = st.multiselect("지역", available, default=available)
    st.divider()
    st.caption("소비액·결제건수는 검증된 소비 통계가 연결된 경우에만 표시됩니다.")

tabs = st.tabs(["전국 개요", "소비 트렌드", "지역 분석", "업종·사업체", "식재료 가격", "AI 예측", "데이터 안내"])

with tabs[0]:
    st.subheader("전국 외식업 현황")
    c1, c2, c3 = st.columns(3)
    if not spending.empty and "spending_amount" in spending:
        c1.metric("관측 소비액 합계", f'{spending["spending_amount"].sum():,.0f}')
    else:
        c1.metric("소비액", "데이터 연결 필요")
    if not businesses.empty and "business_id" in businesses:
        c2.metric("관측 사업체 수", f'{businesses["business_id"].nunique():,}')
    else:
        c2.metric("사업체 현황", "데이터 연결 필요")
    if not industry.empty:
        c3.metric("산업 통계 행 수", f"{len(industry):,}")
    else:
        c3.metric("산업 통계", "데이터 연결 필요")
    st.info("인허가·상가 데이터는 사업체 공급 현황을 나타냅니다. 실제 소비액과는 별도 지표입니다.")
    st.markdown("**데이터 준비 상태**")
    st.write({
        "소비 통계": "연결됨" if not spending.empty else "미연결",
        "사업체 현황": "연결됨" if not businesses.empty else "미연결",
        "산업 통계": "연결됨" if not industry.empty else "미연결",
        "식재료 가격": "연결됨" if not prices.empty else "미연결",
    })

with tabs[1]:
    st.subheader("소비 트렌드")
    if spending.empty:
        st.warning("소비 통계 데이터가 아직 없습니다. KOSIS 또는 이용 권한을 확보한 카드사 집계 데이터를 연결하세요.")
    elif {"month", "spending_amount"}.issubset(spending.columns):
        df = spending.copy()
        df["month"] = pd.to_datetime(df["month"], errors="coerce")
        if selected_regions and "region" in df:
            df = df[df["region"].isin(selected_regions)]
        group_cols = ["month"]
        if "category" in df:
            group_cols.append("category")
        chart = df.groupby(group_cols, as_index=False)["spending_amount"].sum()
        st.plotly_chart(px.line(chart, x="month", y="spending_amount", color="category" if "category" in chart else None, markers=True, title="월별 외식 소비액"), use_container_width=True)
    else:
        st.error("consumer_spending.csv 필수 컬럼: month, spending_amount (선택: region, category, source)")

with tabs[2]:
    st.subheader("지역별 분석")
    if businesses.empty:
        st.warning("사업체 데이터가 아직 없습니다. 인허가 또는 상가정보 데이터를 정제해 연결하세요.")
    elif "region" in businesses.columns:
        df = businesses.copy()
        if selected_regions:
            df = df[df["region"].isin(selected_regions)]
        counts = df.groupby("region", as_index=False).size().rename(columns={"size": "business_count"})
        st.plotly_chart(px.bar(counts.sort_values("business_count", ascending=False), x="region", y="business_count", title="지역별 관측 사업체 수"), use_container_width=True)
        st.dataframe(counts.sort_values("business_count", ascending=False), use_container_width=True)
    else:
        st.error("business_status.csv 필수 컬럼: business_id, region (선택: category, status, opened_at, closed_at)")

with tabs[3]:
    st.subheader("업종·사업체 분석")
    if businesses.empty:
        st.info("사업체 원천 데이터를 연결하면 업종별·영업상태별 분포를 표시합니다.")
    elif "category" in businesses.columns:
        cat = businesses.groupby("category", as_index=False).size().rename(columns={"size": "business_count"})
        st.plotly_chart(px.bar(cat.sort_values("business_count", ascending=False), x="category", y="business_count", title="업종별 사업체 수"), use_container_width=True)
    st.caption("사업체 수는 해당 데이터의 수집 범위와 기준일에 영향을 받습니다.")

with tabs[4]:
    st.subheader("식재료 가격")
    if prices.empty:
        st.warning("KAMIS 등에서 확보한 식재료 가격 데이터가 아직 없습니다.")
    elif {"date", "item", "price"}.issubset(prices.columns):
        df = prices.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        items = sorted(df["item"].dropna().astype(str).unique())
        chosen = st.selectbox("품목", items)
        view = df[df["item"].astype(str) == chosen]
        st.plotly_chart(px.line(view, x="date", y="price", title=f"{chosen} 가격 추이"), use_container_width=True)
    else:
        st.error("food_prices.csv 필수 컬럼: date, item, price")

with tabs[5]:
    st.subheader("AI 월별 소비 예측")
    if spending.empty or not {"month", "spending_amount"}.issubset(spending.columns):
        st.info("월별 소비액 데이터가 연결되면 예측 모델을 실행할 수 있습니다.")
    else:
        region = st.selectbox("예측 지역", ["전체"] + sorted(spending["region"].dropna().astype(str).unique().tolist()) if "region" in spending else ["전체"])
        series = spending.copy()
        if region != "전체" and "region" in series:
            series = series[series["region"].astype(str) == region]
        result = forecast_monthly(series)
        if result.empty:
            st.warning("예측을 위해서는 최소 18개월의 유효한 월별 데이터가 필요합니다.")
        else:
            st.plotly_chart(px.line(result, x="month", y="spending_amount", color="kind", markers=True, title="실제값 및 예측값"), use_container_width=True)
            st.caption("초기 기준 모델: Random Forest. 예측은 참고용이며 데이터 양·계절성·외부 충격에 따라 오차가 발생합니다.")

with tabs[6]:
    st.subheader("데이터 사전 및 출처")
    st.markdown("""
    - **소비 데이터**: 실제 소비액·결제건수 등 제공기관의 집계값. 인허가 자료로 대체하지 않습니다.
    - **사업체 데이터**: 음식점 인허가·상가정보. 사업체 공급 및 영업상태 분석에 사용합니다.
    - **산업 통계**: KOSIS·aT FIS 등에서 제공하는 통계값.
    - **가격 데이터**: KAMIS 등 식재료 가격.
    - **기업 데이터**: DART 공시 기반 재무정보(별도 모듈 확장 대상).
    
    원천기관의 이용약관, 재배포 조건, 갱신 주기, 통계 정의를 확인하고 데이터별 출처·기준일을 함께 보관하세요.
    """)
    for name, frame in [("소비 통계", spending), ("사업체 현황", businesses), ("산업 통계", industry), ("식재료 가격", prices)]:
        with st.expander(f"{name} 미리보기 ({len(frame):,}행)"):
            if frame.empty:
                st.write("데이터 없음")
            else:
                st.dataframe(frame.head(100), use_container_width=True)
