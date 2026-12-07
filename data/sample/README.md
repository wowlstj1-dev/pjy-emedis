# 데이터 파일 스키마

이 디렉터리에는 실제 관측값이 아닌 스키마 안내만 둡니다. 운영 데이터는 `data/processed/`에 CSV로 저장합니다.

- `consumer_spending.csv`: month, spending_amount, region(선택), category(선택), source(선택)
- `business_status.csv`: business_id, region, category(선택), status(선택), opened_at(선택), closed_at(선택)
- `industry_stats.csv`: date 또는 month, indicator, value, region(선택), source(선택)
- `food_prices.csv`: date, item, price, unit(선택), source(선택)

날짜 형식은 ISO 형식(YYYY-MM 또는 YYYY-MM-DD)을 권장합니다. 금액·가격의 단위와 통계 기준은 별도 메타데이터로 기록하세요.
